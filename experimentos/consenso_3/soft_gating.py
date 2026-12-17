"""C3: ponderación sintética de máscaras ya extraídas, una rama por llamada."""
import hashlib
import json
import math

import numpy as np


TAU_CONFIG = 1e-12  # Decisión específica del piloto.
RISK_KEYS = {
    "branch_sdv": {"e_proj", "e_quad", "e_decay"},
    "branch_sdi": {"e_proj", "e_quad", "e_sil"},
}
REQUIRED = {
    "branch", "declared_ids", "admitted_ids", "channels", "fusion_domain",
    "mask_extraction_mode", "band_edges_hz", "bin_hz", "descriptor_ids",
    "softmax_temperature", "alpha_reg", "alpha_pen", "band_smooth_radius",
    "temporal_ema", "smoothing_causality", "den_eps", "sum_tol",
}
OPTIONAL = {"model_profiles", "prior_weights", "penalty_convex_weights", "complementary_pair"}


def _require(condition, field):
    if not condition:
        raise ValueError(f"Inválido: {field}")


def _number(value, field):
    _require(type(value) in (int, float), field)
    try:
        value = float(value)
    except OverflowError as exc:
        raise ValueError(f"Inválido: {field}") from exc
    _require(math.isfinite(value), field)
    return value


def _ids(seq, field, *, nonempty=False):
    _require(type(seq) is list and (seq or not nonempty), field)
    _require(all(type(v) is str and v and v == v.strip() for v in seq), field)
    _require(len(set(seq)) == len(seq), field)
    return seq


def _row(values, length, field):
    _require(type(values) is list and len(values) == length, field)
    return np.array([_number(v, field) for v in values], dtype=np.float64)


def _convex(row, tol, field):
    _require(np.all((0 <= row) & (row <= 1)), field)
    mass = math.fsum(row)
    _require(mass > 0 and abs(mass - 1) <= tol, field)
    return row / mass, mass


def _normalize(vector, floor, tol):
    if not np.isfinite(vector).all() or np.any((vector < 0) | (vector > 1)):
        return None
    mass = math.fsum(vector)
    if mass <= floor or abs(mass - 1) > tol:
        return None
    result = vector / mass
    if np.any(result > 1) or abs(math.fsum(result) - 1) > tol:
        return None
    return result


def _array(array, shape, field):
    _require(type(array) is np.ndarray and array.dtype == np.float64 and array.shape == shape,
             field)


def _prepare(config):
    _require(type(config) is dict and REQUIRED <= config.keys() <= REQUIRED | OPTIONAL, "config")
    branch = config["branch"]
    _require(type(branch) is str and branch in RISK_KEYS, "branch")
    _require(type(config["channels"]) is list and all(type(c) is str for c in config["channels"])
             and config["channels"] == ["L", "R"], "channels")
    _require(type(config["fusion_domain"]) is str and config["fusion_domain"] == "mask_stft",
             "fusion_domain")
    _require(type(config["mask_extraction_mode"]) is str
             and config["mask_extraction_mode"] in ("projected_real", "magnitude_ratio"),
             "mask_extraction_mode")
    _require(type(config["smoothing_causality"]) is str
             and config["smoothing_causality"] == "causal_ema", "smoothing_causality")
    declared = _ids(config["declared_ids"], "declared_ids")
    admitted = _ids(config["admitted_ids"], "admitted_ids")
    _require(set(admitted) <= set(declared), "admitted_ids")
    pair = _ids(config["complementary_pair"], "complementary_pair") if "complementary_pair" in config else []
    _require(not pair or (len(pair) == 2 and set(pair) <= set(declared)), "complementary_pair")
    descriptors = _ids(config["descriptor_ids"], "descriptor_ids")
    edges, bins = config["band_edges_hz"], config["bin_hz"]
    _require(type(edges) is list and len(edges) >= 2 and type(bins) is list and bins, "grid")
    edges, bins = _row(edges, len(edges), "band_edges_hz"), _row(bins, len(bins), "bin_hz")
    _require(0 <= edges[0] <= bins[0] <= bins[-1] <= edges[-1]
             and np.all(edges[1:] > edges[:-1]) and np.all(bins[1:] > bins[:-1]), "grid")
    centers = edges[:-1] + (edges[1:] - edges[:-1]) / 2
    _require(np.all(centers[1:] > centers[:-1]), "band_centers")
    owners = np.minimum(np.searchsorted(edges, bins, side="right") - 1, len(centers)-1)
    band_count = len(centers)
    radius = config["band_smooth_radius"]
    _require(type(radius) is int and radius >= 0, "band_smooth_radius")
    beta, a_reg, a_pen, ema, den, tol = (
        _number(config[k], k) for k in ("softmax_temperature", "alpha_reg", "alpha_pen",
                                         "temporal_ema", "den_eps", "sum_tol"))
    _require(min(beta, a_reg, a_pen) >= 0 and 0 <= ema < 1 and 0 < den < 1 and 0 < tol < 1,
             "parámetros de gating")
    adjustments = {}
    profiles = config.get("model_profiles", {})
    _require(type(profiles) is dict and set(profiles) <= set(declared), "model_profiles")
    theta = {}
    for model, matrix in profiles.items():
        _require(type(matrix) is list and len(matrix) == band_count, "model_profiles")
        rows = []
        for b, row in enumerate(matrix):
            key = f"model_profiles.{model}.{b}"
            effective, mass = _convex(_row(row, len(descriptors), key), TAU_CONFIG, key)
            rows.append(effective)
            if mass != 1:
                adjustments[key] = mass
        theta[model] = rows

    penalties = config.get("penalty_convex_weights", {})
    _require(type(penalties) is dict and set(penalties) <= RISK_KEYS[branch],
             "penalty_convex_weights")
    risk_ids = sorted(penalties)
    omega = {}
    if risk_ids:
        key = "penalty_convex_weights"
        row, mass = _convex(_row([penalties[k] for k in risk_ids], len(risk_ids), key),
                            TAU_CONFIG, key)
        omega = dict(zip(risk_ids, row, strict=True))
        if mass != 1:
            adjustments[key] = mass

    prior = None
    if "prior_weights" in config:
        weights = config["prior_weights"]
        _require(type(weights) is dict and set(weights) == set(declared), "prior_weights")
        rows = {k: _row(weights[k], band_count, "prior_weights") for k in declared}
        for b in range(band_count):
            row = np.array([rows[k][b] for k in declared])
            _require(np.all(row > 0), "prior_weights")
            _convex(row, min(tol, 1e-12), "prior_weights")
        if len(admitted) >= 2:
            prior = np.array([rows[k] for k in admitted]).T
    if len(admitted) >= 2 and prior is None:
        prior = np.ones((band_count, len(admitted)))
    if prior is not None:
        for b, row in enumerate(prior):
            mass = math.fsum(row)
            if "prior_weights" in config and mass != 1:
                adjustments[f"admitted_prior.{b}"] = mass
            row /= mass
            _require(np.all(row > 0) and _normalize(row, den, tol) is not None, "prior efectivo")
    fingerprint = hashlib.sha256(json.dumps(config, sort_keys=True, allow_nan=False,
                                             separators=(",", ":")).encode()).hexdigest()
    return (centers, bins, owners, prior, theta, omega, adjustments, fingerprint,
            (beta, a_reg, a_pen, ema, den, tol, min(radius, band_count)), pair)


def _softmax(prior, score, beta, den, tol):
    maximum = float(max(score))
    with np.errstate(over="ignore", under="ignore"):
        # Center before an expansive multiplication; scale first for beta < 1
        # so subtraction of large opposing scores does not overflow unnecessarily.
        if beta < 1:
            shifted = beta * score - beta * maximum
        else:
            shifted = beta * (score - maximum)
        logits = np.log(prior) + shifted
        peak = max(logits)
        exps = np.exp(logits - peak)
    mass = math.fsum(exps)
    log_denominator = beta * maximum + float(peak) + math.log(mass)
    if log_denominator <= math.log(den):
        return None
    weights = prior.copy() if beta == 0 or np.all(score == maximum) else exps / mass
    return weights if _normalize(weights, den, tol) is not None else None


def _interpolate(weights, bins, centers):
    return np.stack([np.interp(bins, centers, row) for row in weights.T], axis=-1)


def soft_gating(config, descriptors, risks, masks, guide_modes):
    """Compute C3 weights and a synthetic mask; shapes are defined in the report contract."""
    (centers, bins, owners, prior, theta, omega, adjustments, fingerprint,
     (beta, a_reg, a_pen, ema, den, tol, radius), pair) = _prepare(config)
    ids = config["admitted_ids"]
    k, b_count, f_count = len(ids), len(centers), len(bins)
    report = dict(status="BLOCKED", reason=None, branch=config["branch"], model_order=ids.copy(),
                  tau_config=TAU_CONFIG, config_sha256=fingerprint,
                  configuration_adjustment_masses=adjustments, fallbacks=[], weight_vectors=[])
    if k < 2 or (k == 2 and set(pair) != set(ids)):
        report["reason"] = "insufficient_k" if k < 2 else "complementarity_not_attested"
        return None, report
    _require(type(guide_modes) is list and len(guide_modes) == k
             and all(type(m) is str and m == config["mask_extraction_mode"] for m in guide_modes),
             "guide_modes")
    _require(type(masks) is np.ndarray and masks.ndim == 4 and masks.shape[2] > 0, "masks")
    t_count = masks.shape[2]
    _array(masks, (k, 2, t_count, f_count), "masks")
    _require(np.isfinite(masks).all() and np.all((0 <= masks) & (masks <= 1)), "masks")
    _array(descriptors, (2, t_count, b_count, len(config["descriptor_ids"])), "descriptors")
    _require(type(risks) is dict and set(risks) == set(omega), "risks")
    for key in omega:
        _array(risks[key], (k, 2, t_count, b_count), key)

    prior_bins = []
    for row in _interpolate(prior, bins, centers):
        normalized = _normalize(row, den, tol)
        _require(normalized is not None, "prior interpolado")
        prior_bins.append(normalized)
    prior_bins = np.stack(prior_bins)
    instant = np.full((2, t_count, b_count, k), np.nan)
    smooth = np.full_like(instant, np.nan)
    interpolated = np.full((2, t_count, f_count, k), np.nan)
    effective = np.empty_like(interpolated)
    output = np.empty((2, t_count, f_count))
    vector_ids = {}

    def vector_ref(vector):
        key = tuple(vector)
        if key not in vector_ids:
            vector_ids[key] = len(vector_ids)
            report["weight_vectors"].append(vector.tolist())
        return vector_ids[key]

    for c, channel in enumerate(("L", "R")):
        previous = None
        for t in range(t_count):
            work = prior.copy()
            band_causes = {}
            for b in range(b_count):
                cue = descriptors[c, t, b]
                risk = {key: risks[key][:, c, t, b] for key in omega}
                if (not np.all((0 <= cue) & (cue <= 1))
                        or any(not np.all((0 <= r) & (r < 1)) for r in risk.values())):
                    band_causes[b] = ("instant", "invalid_indicator")
                    continue
                affinity = np.array([math.fsum(theta[m][b] * cue) if m in theta else 0.0
                                     for m in ids])
                penalty = np.zeros(k)
                for key in omega:  # Lexicographic order from _prepare.
                    penalty += omega[key] * risk[key]
                with np.errstate(over="ignore", invalid="ignore"):
                    score = a_reg * affinity - a_pen * penalty
                vector = _softmax(prior[b], score, beta, den, tol) if np.isfinite(score).all() else None
                if vector is None:
                    band_causes[b] = ("instant", "invalid_softmax_or_score")
                else:
                    instant[c, t, b] = work[b] = vector
            current = prior.copy()
            for b in range(b_count):
                if b in band_causes:
                    continue
                vector = work[max(0, b-radius):b+radius+1].mean(axis=0)
                if previous is not None:
                    vector = ema * previous[b] + (1 - ema) * vector
                vector = _normalize(vector, den, tol)
                if vector is None:
                    band_causes[b] = ("smoothing", "invalid_smoothed_weights")
                else:
                    smooth[c, t, b] = current[b] = vector
            previous = current
            candidates = _interpolate(current, bins, centers)
            interpolated[c, t] = candidates
            # A fallback band can affect neighboring bins via interpolation.
            # Record that influence separately from bins whose weights are replaced.
            for f, row in enumerate(candidates):
                b = int(owners[f])
                normalized = _normalize(row, den, tol)
                cause = band_causes.get(b)
                if cause is None and normalized is None:
                    cause = "interpolation", "invalid_interpolated_weights"
                if cause is not None:
                    normalized = prior_bins[f]
                    report["fallbacks"].append(dict(
                        branch=config["branch"], channel=channel, frame=t, band=b, bin=f,
                        stage=cause[0], reason=cause[1], weight_type="interpolated_prior",
                        vector_ref=vector_ref(normalized), config_sha256=fingerprint))
                effective[c, t, f] = normalized
                output[c, t, f] = math.fsum(normalized * masks[:, c, t, f])
            for b, (stage, reason) in band_causes.items():
                if not np.any(owners == b):
                    report["fallbacks"].append(dict(
                        branch=config["branch"], channel=channel, frame=t, band=b, bin=None,
                        stage=stage, reason=reason, weight_type="band_prior_for_smoothing",
                        vector_ref=vector_ref(prior[b]), config_sha256=fingerprint))
    if not np.isfinite(output).all() or np.any((output < 0) | (output > 1)):
        report.update(status="FAIL", reason="combined_mask_out_of_range")
        return None, report
    report["status"] = "PASS_LIMITED"
    return dict(mask=output, instant=instant, smoothed=smooth,
                interpolated=interpolated, applied=effective), report
