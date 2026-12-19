"""Reviewed C4 and experimental C6; no real-audio campaign entry point."""
from enum import Enum
import os
from pathlib import Path

import numpy as np
import soundfile as sf

from experimentos.consenso_1 import consenso as c1
from experimentos.consenso_1.adaptador_termux import publish
from experimentos.consenso_4 import consenso as c4
from experimentos.integracion_c1_c6.consensos import (
    BRANCHES, _bind_identity, _c6, _digest, _geometry, _grid, _inspect_export,
    _json, _private_output_parent, _render_mask, _transform,
)
from experimentos.integracion_c1_c6.publicacion import failure_report, promote, staging
from experimentos.integracion_c1_c6.preparacion import WavPreparation, _ReviewedCase, _exact_fields

_INPUT_ERRORS = (ValueError, KeyError, TypeError, OSError, sf.LibsndfileError)
_DSP_ERRORS = (*_INPUT_ERRORS, ArithmeticError, np.linalg.LinAlgError)


class ReviewedAuthorization(Enum):
    """Confirma la intención del llamador; no acredita su identidad."""

    OWNER_APPROVED_THIS_RUN = "explicit_operator_confirmation"


def _c4_branch(case, name, spec, stage, state):
    c4.check_config(spec)
    entries, guides = case.admit(name, 3)
    ids = [e["provenance"]["model"]["model_id"] for e in entries]
    c4.prior_weights(spec, ids)
    state.update(admission="PASS_LIMITED", inputs=entries)
    native = state["native"] = {}
    signal = c4.render_admitted_branch(name, spec, ids, guides, case.mix,
                                      case.info["sample_rate"], stage, native)
    if signal is None:
        state.update(status="FAIL" if native["status"] == "FAILED" else "BLOCKED",
                     reason=native["incidents"])
        return
    state["export"] = _inspect_export(stage, stage / native["wav"], case.info, native["wav_sha256"])
    if state["export"]["subtype"] != "DOUBLE":
        raise ValueError("unexpected_c4_output_subtype")
    state["status"] = "PASS_LIMITED"


def _c6_branch(case, name, spec, stage, state):
    state["stage"] = "preparation"
    prepared, diagnostic = case.prepare("c6", name, spec)
    state.update(admission="PASS_LIMITED", preparation=diagnostic)
    info = case.mix_info
    transform = _transform(prepared["stft_params"], info)
    key, shape = _grid(transform, prepared["stft_params"], info)
    _bind_identity(prepared["context"], name, info, key)
    state.update(stage="processing", grid_id=key)
    mask = _c6(prepared, name, state)
    state["stage"] = "export"
    state["export"] = _render_mask(stage, name, case.mix, info, transform, shape, mask)
    state["status"] = "PASS_LIMITED"


def _initialize(method, manifest_path, config_path, review_path, progress):
    progress["stage"] = "manifest"
    manifest_path = manifest_path.resolve(strict=True)
    manifest_bytes = manifest_path.read_bytes()
    manifest = c1.parse(manifest_bytes, "reviewed manifest")
    _exact_fields(manifest, ("admission_mode", "mix", "branches"), "invalid_reviewed_manifest")
    c1.require(manifest["admission_mode"] == "reviewed_real", "reviewed_manifest_required")
    _exact_fields(manifest["branches"], BRANCHES, "invalid_branch_slots")
    progress["stage"] = "configuration"
    config_bytes = config_path.resolve(strict=True).read_bytes()
    config = c1.parse(config_bytes, "reviewed configuration")
    _exact_fields(config, BRANCHES, "invalid_config_slots")
    progress["stage"] = "review"
    review_path = review_path.resolve(strict=True)
    # Parse the trusted registry once before creating staging or running DSP.
    reviews = c1.read_reviews(review_path, manifest_path.parent)
    progress["stage"] = "mix"
    if method == "c4":
        case = _ReviewedCase(manifest_path.parent, manifest["mix"], manifest["branches"], review_path)
        reviewed = case
    else:
        case = WavPreparation(manifest_path.parent, manifest["mix"], manifest["branches"],
                              trusted_review_path=review_path)
        reviewed = case._case
    reviewed.reviews = lambda: reviews
    return case, config, manifest_bytes, config_bytes


def _execute(method, case, config, manifest_bytes, config_bytes, stage):
    info = case.info if method == "c4" else case.mix_info
    report = dict(method=method, variant="h3" if method == "c6" else "c4_1b",
                  scope="reviewed", C7="NOT_EXECUTED", aislamiento_mismo_uid=False,
                  mix=dict(sha256=info["sha256"], **_geometry(info)),
                  manifest_sha256=_digest(manifest_bytes), config_sha256=_digest(config_bytes),
                  branches={})
    handle = _c4_branch if method == "c4" else _c6_branch
    for name in BRANCHES:
        state = report["branches"][name] = dict(admission=None)
        try:
            handle(case, name, config[name], stage, state)
        except _DSP_ERRORS as exc:
            # Rejections before C4 DSP / in H3 preparation are not exports.
            # Runtime I/O failures from export are not classified as admission.
            status = ("FAIL" if state.get("stage") in ("processing", "export")
                      or state["admission"] is not None or isinstance(exc, ArithmeticError)
                      else "BLOCKED")
            state.pop("export", None)
            state.update(status=status, reason=str(exc) or type(exc).__name__)
            if method == "c4" and "native" in state:
                state["native"].update(status="FAILED", reason=state["reason"])
            name_wav = stage / f"{name.removeprefix('branch_').upper()}.wav"
            name_wav.unlink(missing_ok=True)
    statuses = {state["status"] for state in report["branches"].values()}
    report["status"] = ("FAIL" if "FAIL" in statuses else
                        "PASS_LIMITED" if statuses == {"PASS_LIMITED"} else "BLOCKED")
    return report


def run_reviewed(method, *, manifest, configuration, trusted_review, destination, variant=None,
                 owner_authorization=None):
    """Run one reviewed route after explicit opt-in, independently of documentary admission."""
    expected = ReviewedAuthorization.OWNER_APPROVED_THIS_RUN
    if owner_authorization is not expected:
        presented = owner_authorization is not None
        return dict(method=method, scope="reviewed", status="BLOCKED", stage="authorization",
                    reason="invalid_owner_authorization" if presented else "owner_authorization_required",
                    authorization=dict(presented=presented, mode=None),
                    processing="NOT_EXECUTED", C7="NOT_EXECUTED", branches={})
    if not ((method == "c4" and variant is None) or (method == "c6" and variant == "h3")):
        raise ValueError("reviewed_requires_c4_or_explicit_experimental_h3")
    progress = dict(stage="destination")
    authorization = dict(presented=True, mode=expected.value)
    fd = None
    path = None
    try:
        manifest, configuration, review = (Path(p).resolve()
                                           for p in (manifest, configuration, trusted_review))
        path, fd = _private_output_parent(destination, manifest.parent, configuration, review.parent)
        try:
            os.stat(path.name, dir_fd=fd, follow_symlinks=False)
        except FileNotFoundError:
            pass
        else:
            raise FileExistsError(path)
        prepared = _initialize(method, manifest, configuration, review, progress)
        progress["stage"] = "processing"
        with staging(fd) as (token, stage):
            report = _execute(method, *prepared, stage)
            report["authorization"] = authorization
            report_path = stage / "report.json"
            payload = _json(report) + "\n"
            report_path.write_text(payload, encoding="utf-8")
            if report_path.read_text(encoding="utf-8") != payload:
                raise OSError("report_readback_mismatch")
            promote(fd, token, stage, path, publisher=publish)
            return report
    except _INPUT_ERRORS as exc:
        if progress["stage"] not in ("destination", "processing"):
            report = dict(method=method, variant="h3" if method == "c6" else "c4_1b",
                          scope="reviewed", status="BLOCKED", stage=progress["stage"],
                          reason=str(exc) or type(exc).__name__, cause=type(exc).__name__,
                          processing="NOT_EXECUTED", C7="NOT_EXECUTED", branches={},
                          authorization=authorization)
            try:
                failure_report(path, fd, (_json(report) + "\n").encode("utf-8"))
            except _INPUT_ERRORS as failure:
                report["diagnostic_write_error"] = str(failure)
            return report
        if progress["stage"] == "destination":
            # Preserve the public destination exception contract.
            exc.add_note("No se pudo publicar un diagnóstico en el destino solicitado.")
        raise
    finally:
        if fd is not None:
            os.close(fd)
