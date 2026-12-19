"""Selector C1–C6 para expedientes sintéticos; no mezcla consensos."""

import hashlib
import json
import os
from dataclasses import asdict
from pathlib import Path
import stat
import subprocess
import sys

import numpy as np
import soundfile as sf

from experimentos.consenso_1 import consenso as c1
from experimentos.consenso_2 import consenso_robusto as c2
from experimentos.consenso_5.nucleo_log_ratios import aggregate_log_ratios
from experimentos.consenso_6.h3 import HuberConfig, h3_des_bounded_aggregation


BRANCHES = ("branch_sdv", "branch_sdi")
EXPERIMENTS = Path(__file__).resolve().parents[1]
SCRIPTS = {
    "c1": ("consenso_1/consenso.py", ("config", "trusted_review")),
    "c3": ("v2_evaluaciones/elis/motor/c3_cli.py", ("manifest",)),
    "c4": ("consenso_4/consenso.py", ("config", "manifest")),
}
SCOPES = {"branch_sdv": "instrumental_full", "branch_sdi": "full_vocal_with_reverb"}


def _json(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True)


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _array_record(data):
    return dict(sha256=_digest(data.tobytes(order="C")), shape=list(data.shape),
                dtype=data.dtype.str)


def _geometry(info):
    return {key: info[key] for key in ("frames", "sample_rate", "channels")}


def _inspect_export(root, path, info, expected_hash):
    data = path.read_bytes()
    digest = _digest(data)
    if digest != expected_hash:
        raise ValueError("export_sha256_mismatch")
    with sf.SoundFile(path) as reader:
        if reader.format != "WAV" or (reader.frames, reader.samplerate, reader.channels) != (
            info["frames"], info["sample_rate"], info["channels"]
        ):
            raise ValueError("export_geometry_mismatch")
        samples = hashlib.sha256()
        for block in reader.blocks(blocksize=4096, dtype="float64", always_2d=True):
            if not np.isfinite(block).all():
                raise ValueError("export_nonfinite")
            samples.update(block.astype("<f8", copy=False).tobytes())
        subtype = reader.subtype
    return dict(path=path.relative_to(root).as_posix(), sha256=digest,
                sample_sha256_f64le=samples.hexdigest(), subtype=subtype, **_geometry(info))


def _native(method, request, root, report):
    script, keys = SCRIPTS[method]
    paths = [Path(request[key]).resolve(strict=True) for key in keys]
    report["input_documents"] = {key: _digest(path.read_bytes()) for key, path in zip(keys, paths)}
    if method == "c1":
        config = c1.parse(paths[0].read_bytes(), "configuración")
        c1.require(config.get("profile") == "core4" and config.get("variant") in
                   ("avg_wave", "projected_real"), "c1_requires_core4_and_explicit_variant")
        report["requested_variant"] = config["variant"]
    native = root / "native"
    args = [str(path) for path in paths] + [str(native)]
    if method == "c1":
        args = [str(paths[0]), str(native), "--trusted-review-path", str(paths[1])]
    result = subprocess.run([sys.executable, str(EXPERIMENTS / script), *args],
                            capture_output=True, text=True, check=False)
    report["native_exit_code"] = result.returncode
    native_path = native / "report.json"
    if not native_path.is_file():
        if method in ("c3", "c4") and result.returncode == 1 and result.stderr.startswith(
            "C3:" if method == "c3" else "FAILED:"
        ):
            raise ValueError(result.stderr.strip())
        raise RuntimeError(f"native_report_missing: {result.stderr.strip()}")
    data = native_path.read_bytes()
    raw = json.loads(data)
    report["native_report"] = dict(path="native/report.json", sha256=_digest(data),
                                   status=raw["status"])
    info = raw.get("mix" if method == "c4" else "mix_original")
    if info is not None:
        if method == "c3":
            info = {**info, "frames": info["num_samples"]}
        if method == "c4":
            info = {**info, "sample_rate": info["rate"]}
        report["mix"] = {"sha256": info["sha256"], **_geometry(info)}
    for branch, state in report["branches"].items():
        short = branch.removeprefix("branch_")
        native_state = raw["branches"][branch if method == "c4" else short]
        state["native_status"] = native_state.get("status")
        if method == "c4":
            filename, digest = native_state.get("wav"), native_state.get("wav_sha256")
        elif method == "c1":
            filename, digest = native_state.get("output"), native_state.get("output_sha256")
            state["dispatched_variant"] = native_state.get("variant")
        else:
            entry = raw["outputs"].get(short, {})
            filename, digest = entry.get("file_path"), entry.get("sha256")
        if filename is None:
            state.update(status="BLOCKED", reason=native_state.get("reason") or
                         native_state.get("incidents") or "native_export_unavailable")
        else:
            try:
                if filename != f"{short.upper()}.wav":
                    raise ValueError("unexpected_export_path")
                state.update(status="PASS_LIMITED",
                             export=_inspect_export(root, native / filename, info, digest))
                if method == "c1":
                    state["export"]["variant"] = native_state["exported_variant"]
            except (ValueError, OSError, sf.LibsndfileError) as exc:
                state.update(status="FAIL", reason=str(exc))


def _grid(transform, stft_params, info):
    """Bind the full analysis/synthesis profile and the geometry to a grid ID."""
    shape = (2, len(transform.offsets), transform.n // 2 + 1)
    key = _digest(_json(dict(stft_params=stft_params, geometry=_geometry(info),
                             channels=["L", "R"], shape=shape)).encode("utf-8"))
    return key, shape


def _transform(stft_params, info):
    required = {"n_fft", "hop_length", "center_padding", "analysis_window", "synthesis_window"}
    if not isinstance(stft_params, dict) or set(stft_params) != required:
        raise ValueError("invalid_stft_params")
    return c1.Transform(stft_params, info["frames"])


def mask_grid(stft_params, mix_geometry):
    """Return (grid_id, (2,T,F)) to bind precomputed masks to this exact grid."""
    return _grid(_transform(stft_params, mix_geometry), stft_params, mix_geometry)


def _bind_identity(context, name, info, grid_id):
    if not isinstance(context, dict) or context.get("branch") != name:
        raise ValueError("branch_mismatch")
    if context.get("target_scope") != SCOPES[name]:
        raise ValueError("target_scope_mismatch")
    if context.get("mix_sha256") != info["sha256"]:
        raise ValueError("mix_sha256_mismatch")
    if context.get("grid_id") != grid_id:
        raise ValueError("mask_grid_mismatch")
    if context.get("channels") != ["L", "R"]:
        raise ValueError("channel_order_mismatch")


def _c6(spec, name, state):
    args = dict(spec["h3"])
    if "branch" in args:
        raise ValueError("branch_is_bound_by_context")
    if args.get("stage_domain") != "soft_mask_proj":
        raise ValueError("bridge_requires_soft_mask_proj")
    if isinstance(args.get("huber"), dict):
        args["huber"] = HuberConfig(**args["huber"])
    values, scores = spec["values"], spec["total_scores"]
    if not isinstance(values, np.ndarray) or not isinstance(scores, np.ndarray):
        raise ValueError("values_and_scores_must_be_arrays")
    mask, state["consensus"] = h3_des_bounded_aggregation(values, scores, branch=name, **args)
    state["inputs"] = {"values": _array_record(values), "total_scores": _array_record(scores)}
    state["h3_parameters"] = {
        key: asdict(value) if type(value) is HuberConfig
        else np.asarray(value).tolist() if key in ("band_edges", "band_kernel")
        else value.item() if isinstance(value, np.generic) else value
        for key, value in args.items()
    }
    return mask


def _render_mask(root, name, mix, info, transform, shape, mask):
    if mask.shape != shape or not np.isfinite(mask).all() or np.any((mask < 0) | (mask > 1)):
        raise ValueError("aggregate_mask_shape_finiteness_or_range")
    output = np.empty_like(mix)
    for c in range(2):
        padded = transform.pad_signal(mix[:, c])
        result = np.zeros(transform.length)
        for frame, offset in enumerate(transform.offsets):
            spectrum = transform.analyze(padded, offset)
            transform.accumulate(result, offset, (1 - mask[c, frame]) * spectrum)
        output[:, c] = transform.crop(result)
    path = root / f"{name.removeprefix('branch_').upper()}.wav"
    try:
        digest, _ = c1.encode(path, output, info)
        return _inspect_export(root, path, info, digest)
    except (ValueError, OSError, sf.LibsndfileError):
        path.unlink(missing_ok=True)
        raise


def _array_methods(method, request, root, report):
    preparation = None
    if "wav_estimates" in request:
        if method not in ("c2", "c6"):
            raise ValueError("wav_preparation_requires_c2_or_c6")
        from experimentos.integracion_c1_c6.preparacion import WavPreparation

        preparation = WavPreparation(request["case_root"], request["mix"], request["wav_estimates"],
                                     trusted_review_path=request["trusted_review"])
        mix, info = preparation.mix, preparation.mix_info
    else:
        _, mix, info = c1.audio(Path(request["case_root"]).resolve(strict=True), request["mix"])
    report["mix"] = {"sha256": info["sha256"], **_geometry(info)}
    branches = request["branches"]
    if not isinstance(branches, dict) or set(branches) - set(BRANCHES):
        raise ValueError("invalid_branch_slots")
    aggregates = {}
    for name, state in report["branches"].items():
        try:
            spec = branches[name]
            if method == "c5":
                if set(spec) != {"L", "R"}:
                    raise ValueError("c5_requires_lr")
                result = {channel: aggregate_log_ratios(**spec[channel]) for channel in ("L", "R")}
                state.update(intermediate=result,
                             intermediate_status="PASS_LIMITED" if all(
                                 r["status"] == "SUCCESS" for r in result.values()) else "BLOCKED",
                             status="BLOCKED", reason="c5_log_aggregate_without_synthesis_contract")
                if state["intermediate_status"] == "BLOCKED":
                    state["reason"] = "c5_log_aggregate_rejected"
                continue
            if preparation is not None:
                spec, state["preparation"] = preparation.prepare(method, name, spec)
            stft_params = spec["stft_params"]
            transform = _transform(stft_params, info)
            key, shape = _grid(transform, stft_params, info)
            _bind_identity(spec["context"], name, info, key)
            metrics = {}
            transform.roundtrip(mix, metrics)
            state.update(grid_id=key, stft_params=stft_params, roundtrip_lr=metrics)
            if method == "c2":
                mask, diagnostic = c2.consensuar_rama(
                    spec["context"], spec["guides"], fusion_domain="mask_stft",
                    robust_method=spec["method"], params=spec["params"])
                aggregates[name] = (mask, diagnostic)
                state["consensus"] = diagnostic
                if mask is None:
                    raise ValueError(diagnostic["reason"])
            else:
                mask = _c6(spec, name, state)
            state["mask"] = _array_record(mask)
            state.update(status="PASS_LIMITED",
                         export=_render_mask(root, name, mix, info, transform, shape, mask))
        except (ValueError, TypeError, KeyError, OSError, FloatingPointError, sf.LibsndfileError) as exc:
            state.update(status="BLOCKED", reason=str(exc))
    if method == "c2":
        # The physical Mix was already verified above, even for a partial output.
        report["declared_mix_coordination"] = c2.coordinar_ramas(
            *(aggregates.get(name) for name in BRANCHES))


def _private_output_parent(destination, *inputs):
    """Open the private parent without accepting links or overlap with inputs."""
    path = Path(destination)
    if path.name in ("", ".", ".."):
        raise ValueError("new_destination_required")
    parent = path.parent.absolute()
    target = parent / path.name
    if parent != parent.resolve(strict=True) or any(
            target.is_relative_to(p) or p.is_relative_to(target) for p in inputs):
        raise ValueError("destination_must_not_overlap_inputs_or_follow_links")
    before = parent.stat(follow_symlinks=False)
    fd = os.open(parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        info = os.fstat(fd)
        if not os.path.samestat(before, info):
            raise ValueError("destination_parent_changed")
        if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077:
            raise ValueError("private_destination_parent_required")
    except BaseException:
        os.close(fd)
        raise
    return target, fd


def run_synthetic(method, request, destination):
    """Run one method, return and write report.json; destination must be new."""
    if method not in ("c1", "c2", "c3", "c4", "c5", "c6"):
        raise ValueError("unknown_consensus")
    if not isinstance(request, dict) or request.get("synthetic_fixture") is not True:
        raise ValueError("synthetic_fixture_required")
    if method == "c5" and "c5_mode" in request:
        required = {"synthetic_fixture", "c5_mode", "case_root", "mix",
                    "wav_estimates", "trusted_review", "branches", "output_subtype"}
        if request["c5_mode"] != "certified_synthesis" or set(request) != required:
            raise ValueError("invalid_c5_certified_synthesis_request")
        # Import lazily: sintesis -> preparacion -> consensos. C5 owns its
        # destination, failure report and dual transaction, including collisions.
        from experimentos.consenso_5.sintesis import synthesize

        target, fd = _private_output_parent(destination,
                                            Path(request["case_root"]).resolve(strict=True),
                                            Path(request["trusted_review"]).resolve().parent)
        try:
            return synthesize(request["case_root"], request["mix"], request["wav_estimates"],
                              request["trusted_review"], request["branches"], target,
                              output_subtype=request["output_subtype"], parent_fd=fd)
        finally:
            os.close(fd)
    root = Path(destination).resolve()
    root.mkdir(exist_ok=False)
    report = dict(schema="c1_c6_synthetic_v1", method=method, C7="NOT_EXECUTED",
                  branches={name: {"status": "NOT_EXECUTED"} for name in BRANCHES})
    try:
        if method in SCRIPTS:
            _native(method, request, root, report)
        else:
            _array_methods(method, request, root, report)
    except (TypeError, KeyError, ValueError, OSError, sf.LibsndfileError) as exc:
        for state in report["branches"].values():
            if state["status"] == "NOT_EXECUTED":
                state.update(status="BLOCKED", reason=str(exc))
    except RuntimeError as exc:
        for state in report["branches"].values():
            if state["status"] == "NOT_EXECUTED":
                state.update(status="FAIL", reason=str(exc))
    statuses = {state["status"] for state in report["branches"].values()}
    report["status"] = ("PASS_LIMITED" if statuses == {"PASS_LIMITED"}
                        else "FAIL" if "FAIL" in statuses else "BLOCKED")
    payload = _json(report)
    (root / "report.json").write_text(payload + "\n", encoding="utf-8")
    return json.loads(payload)
