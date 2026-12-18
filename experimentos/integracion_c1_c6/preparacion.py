"""Expedientes revisados y productores WAV → C2/H3; admisión C4 sin síntesis."""

from copy import deepcopy
from functools import cache
from pathlib import Path
import re

import numpy as np
import soundfile as sf

from experimentos.consenso_1 import consenso as c1
from experimentos.consenso_2.adaptador_mascaras import mask_sha256
from experimentos.consenso_4 import consenso as c4
from experimentos.integracion_c1_c6.consensos import BRANCHES, SCOPES, _digest, _grid, _json, _transform
from experimentos.v2_evaluaciones.elis.motor import consenso_inv3 as i3
from experimentos.v2_evaluaciones.elis.motor.consenso_inv1 import projected_real


def _exact_fields(obj, fields, label):
    c1.require(isinstance(obj, dict) and set(obj) == set(fields), label)


class _ReviewedCase:
    def __init__(self, root, mix, branches, trusted_review_path):
        self.root = Path(root).resolve(strict=True)
        c1.require(isinstance(branches, dict) and set(branches) <= set(BRANCHES),
                   "invalid_branch_slots")
        self.branches = branches
        self.duplicates = c1.duplicates(
            {name: rows for name, rows in branches.items() if isinstance(rows, list)})
        _, self.mix, self.info = c1.audio(self.root, mix)

        @cache
        def reviews():
            return c1.read_reviews(trusted_review_path, self.root)

        self.reviews = reviews

    def admit(self, name, minimum):
        c1.require(name not in self.duplicates, "duplicate_estimate_id_or_sha256")
        rows = self.branches[name]
        c1.require(isinstance(rows, list), "invalid_guide_list")
        c1.require(len(rows) >= minimum, "insufficient_models")
        short = name.removeprefix("branch_")
        metadata, guides = c1.load_branch(self.root, rows, short, "custom", self.info, self.reviews)
        review_root, registry_sha, reviews = self.reviews()
        model_ids = []
        for entry in metadata:
            provenance = entry["provenance"]
            model_id = provenance["model"]["model_id"]
            c1.require(re.fullmatch(r"[A-Za-z0-9_.-]+", model_id), "invalid_model_identity")
            model_ids.append(model_id)
            refs = provenance["artifacts_sha256"]
            digest = entry["audio"]["sha256"]
            review = reviews[(refs["request"], refs["response"], digest)]
            check = c1.mapping(review.get("checks", {}).get("alignment_and_polarity"),
                               "missing_external_alignment_and_polarity_review")
            c1.require(check.get("result") == "consistent", "alignment_or_polarity_not_reviewed")
            _, data = c1.local_bytes(review_root, c1.mapping(check.get("artifact"), "alignment_artifact"))
            alignment = c1.parse(data, "alignment_artifact")
            expected = dict(mix_sha256=self.info["sha256"], estimate_sha256=digest, role=c1.ROLES[short],
                            residual_offset=0, residual_trim=0, residual_latency=0, polarity="coherent")
            c1.require(c1.config_identity(alignment) == c1.config_identity(expected),
                       "alignment_polarity_or_identity_mismatch")
            entry["alignment"] = dict(**alignment, artifact_sha256=_digest(data),
                                      reference=c1.field(check, "reference"), registry_sha256=registry_sha)
        c1.require(len(model_ids) == len(set(model_ids)), "duplicate_model_identity")
        return metadata, guides


def _context(name, case, grid):
    return dict(branch=name, target_scope=SCOPES[name], mix_sha256=case.info["sha256"],
                grid_id=grid, channels=["L", "R"])


def _prepare_branch(case, name, spec, method):
    _exact_fields(spec, ("stft_params", "fusion_domain", "mask_extraction_mode",
                          "projected_epsilon_power", *(
                              ("method", "params") if method == "c2" else ("des", "h3"))),
                  "invalid_preparation_fields")
    c1.require(spec["fusion_domain"] == "mask_stft" and spec["mask_extraction_mode"] == "projected_real",
               "requires_mask_stft_projected_real")
    epsilon = c1.number(spec["projected_epsilon_power"], "projected_epsilon_power")
    c1.require(epsilon > 0, "projected_epsilon_power_must_be_positive")
    metadata, guides = case.admit(name, 3)
    ids = [e["id"] for e in metadata]
    transform = _transform(spec["stft_params"], case.info)
    metrics = {}
    transform.roundtrip(case.mix, metrics)
    grid, shape = _grid(transform, spec["stft_params"], case.info)
    context = _context(name, case, grid)
    values = np.empty((len(ids), *shape), dtype=np.float64)
    des = _DES(spec, name, ids, transform, case.info["sample_rate"], shape) if method == "c6" else None
    for c in range(2):
        padded = transform.pad_signal(case.mix[:, c])
        x = np.stack([transform.analyze(padded, offset) for offset in transform.offsets])
        estimates = [transform.pad_signal(g[:, c]) for g in guides]
        scoring = des.channel(x) if des else None
        for t, offset in enumerate(transform.offsets):
            g = np.stack([transform.analyze(stem, offset) for stem in estimates])
            values[:, c, t] = projected_real(np.broadcast_to(x[t], g.shape), g, epsilon)
            if scoring:
                des.score(c, t, x[t], g, *scoring)
    prepared = dict(context=context, stft_params=deepcopy(spec["stft_params"]))
    if des:
        prepared.update(values=values, total_scores=des.scores, h3=des.h3)
    else:
        strategy = dict(method=spec["method"], params=deepcopy(spec["params"]))
        context.update(mask_extraction_mode="projected_real", dtype=values.dtype.str,
                       frames=shape[1], bins=shape[2], branch_config_sha256=_digest(_json(spec).encode()))
        prepared.update(**strategy, guides=[
            dict(**context, guide_id=e["id"], model_id=e["provenance"]["model"]["model_id"],
                 model_config_sha256=_digest(_json(e["provenance"]["mvsep_config"]).encode()),
                 source_sha256=e["audio"]["sha256"], mask_sha256=mask_sha256(mask), mask=mask)
            for e, mask in zip(metadata, values)])
    return prepared, dict(status="PASS_LIMITED", guides=metadata, roundtrip_lr=metrics, grid_id=grid,
                          configuration=deepcopy(spec))


class _DES:
    def __init__(self, spec, name, ids, transform, rate, shape):
        source = spec["des"]
        _exact_fields(source, ("band_edges_hz", "vocal_band_hz", "energy_floors_and_scales",
                               "transient_params", "des_scale", "alpha_reg", "alpha_pen",
                               "safety_fallback", "tau_config", "prior_weights",
                               "model_profiles", "penalty_convex_weights"), "invalid_des_fields")
        # These soft-gating-only fields are inert in scoring; H3 alone smooths/selects.
        raw = dict(**{k: v for k, v in source.items() if k not in ("des_scale", "alpha_reg", "alpha_pen")},
                   fusion_domain="mask_stft", adaptive_mode="subband_soft_gating",
                   mask_extraction_mode="projected_real", band_scheme="custom_hz_edges",
                   projected_epsilon_power=spec["projected_epsilon_power"],
                   gating_params=dict(softmax_temperature=source["des_scale"],
                                      alpha_reg=source["alpha_reg"], alpha_pen=source["alpha_pen"],
                                      band_smooth_radius=0, temporal_ema=0))
        self.role = c1.ROLES[name.removeprefix("branch_")]
        self.beta = i3._number(source["des_scale"], "des_scale", strict=True)
        c1.require(bool(source["penalty_convex_weights"]), "explicit_convex_risk_weights_required")
        self.config, self.cuts, self.vocal_bins = i3._global_config(raw, self.role, grid=(rate, transform.n))
        self.prior, self.profiles = i3._weights_config(self.config, ids, set(ids), len(self.cuts)-1)
        self.rt = self.config["transient_params"]["hpss_time_kernel"] // 2
        self.rf = self.config["transient_params"]["hpss_freq_kernel"] // 2
        c1.require(self.rt < shape[1] and self.rf < shape[2], "hpss_window_exceeds_grid")
        _, frames, bins = shape
        self.scores = np.empty((len(ids), 2, frames, len(self.cuts)-1))
        # H3 uses bin coordinates; map the declared Hz edges without snapping.
        edges = np.asarray(self.config["band_edges_hz"]) * transform.n / rate
        owners = np.minimum(np.searchsorted(edges, np.arange(bins), side="right")-1, len(edges)-2)
        expected = np.repeat(np.arange(len(self.cuts)-1), np.diff(self.cuts))
        c1.require(np.array_equal(owners, expected), "h3_and_des_band_partitions_disagree")
        self.timing = (transform.hop, rate)
        h3 = spec["h3"]
        permitted = {"stage_domain", "stage_aggregator", "margin_comp", "band_kernel", "lambda_t"}
        optional = {"huber", "h3_huber_init_mode"}
        c1.require(isinstance(h3, dict) and permitted <= set(h3) <= permitted | optional
                   and h3["stage_domain"] == "soft_mask_proj", "invalid_h3_parameters_or_domain")
        self.h3 = dict(**deepcopy(h3), guide_ids=ids, guide_domains=["soft_mask_proj"] * len(ids),
                       band_edges=edges.tolist())

    def channel(self, x):
        halo = np.pad(np.abs(x.T)[None, ...], ((0, 0), (0, 0), (self.rt, self.rt)), mode="edge")
        arrays = (a[0] for a in i3._hpss(halo, self.rt, self.rf, len(x)))
        return (*arrays, i3._State(self.prior))

    def score(self, c, t, x, guides, mag, harmonic, percussion, state):
        with np.errstate(over="raise", invalid="raise", divide="raise", under="ignore"):
            features, risks = i3._indicators(x, guides, mag[:, t], harmonic[:, t], percussion[:, t],
                                            self.cuts, self.vocal_bins, state, self.config, self.role,
                                            timing=self.timing)
            c1.require(np.isfinite(features).all() and all(np.isfinite(r).all() and
                       ((r >= 0) & (r < 1)).all() for r in risks.values()),
                       f"invalid_des_indicators: channel={c}, frame={t}")
            _, logits = i3._total_score(features, risks, self.profiles, self.prior, self.config, self.beta)
            c1.require(np.isfinite(logits).all(), f"nonfinite_des_score: channel={c}, frame={t}")
            self.scores[:, c, t] = logits


class WavPreparation:
    """One verified Mix; branch failures do not leak arrays or affect other branches."""

    def __init__(self, root, mix, branches, *, trusted_review_path):
        self._case = _ReviewedCase(root, mix, branches, trusted_review_path)

    @property
    def mix(self):
        return self._case.mix

    @property
    def mix_info(self):
        return self._case.info

    def prepare(self, method, branch, spec):
        c1.require(method in ("c2", "c6") and branch in BRANCHES, "unsupported_preparation_method_or_branch")
        return _prepare_branch(self._case, branch, spec, method)


def admit_c4_manifest(manifest_path, config, *, trusted_review_path):
    """Explicit reviewed intake, independent of the C4 synthetic renderer."""
    path = Path(manifest_path).resolve(strict=True)
    raw = path.read_bytes()
    manifest = c1.parse(raw, "reviewed C4 manifest")
    _exact_fields(manifest, ("admission_mode", "mix", "branches"), "invalid_c4_admission_manifest")
    c1.require(manifest["admission_mode"] == "reviewed_real", "explicit_reviewed_real_mode_required")
    case = _ReviewedCase(path.parent, manifest["mix"], manifest["branches"], trusted_review_path)
    _exact_fields(config, BRANCHES, "invalid_c4_config_slots")
    result = dict(mode="reviewed_real", processing="NOT_EXECUTED", C7="NOT_EXECUTED",
                  manifest_sha256=_digest(raw), configuration_sha256=_digest(_json(config).encode()),
                  mix=case.info, branches={})
    for name in BRANCHES:
        try:
            entries, _ = case.admit(name, 3)
            c4.check_config(config[name])
            c4.prior_weights(config[name], [e["provenance"]["model"]["model_id"] for e in entries])
            result["branches"][name] = dict(status="PASS_LIMITED", guides=entries)
        except (ValueError, KeyError, OSError, sf.LibsndfileError) as exc:
            result["branches"][name] = dict(status="BLOCKED", reason=str(exc))
    result["status"] = ("PASS_LIMITED" if all(r["status"] == "PASS_LIMITED" for r in result["branches"].values())
                        else "BLOCKED")
    return result
