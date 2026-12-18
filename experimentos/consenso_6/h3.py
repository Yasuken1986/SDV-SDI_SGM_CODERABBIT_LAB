"""Synthetic H3 over precomputed real masks and total DES scores (one branch)."""

from collections import Counter
from dataclasses import dataclass
import math

import numpy as np


TOPOLOGY = "h3_des_bounded_aggregation"
MODES = ("linear_within_des", "huber_within_des")
DOMAINS = ("soft_mask_proj", "soft_mask_mag")


@dataclass(frozen=True)
class HuberConfig:
    huber_delta: float
    min_scale_floor: float
    max_iters: int
    conv_tol: float
    den_eps: float


def _real_array(value, field):
    array = np.asarray(value)
    if array.dtype.kind not in "iuf" or array.dtype.itemsize > 8:
        raise ValueError(f"{field}: real binary64-compatible values required")
    array = array.astype(np.float64, copy=False)
    if not np.isfinite(array).all():
        raise ValueError(f"{field}: non-finite values")
    return array


def _finite_param(value, field):
    if type(value) not in (int, float):
        raise ValueError(f"{field}: expected a finite scalar")
    try:
        if math.isfinite(value):
            return float(value)
    except OverflowError:
        pass
    raise ValueError(f"{field}: expected a finite scalar")


def _instant_des(scores, margin):
    peak = float(max(scores))
    eligible = scores >= peak - margin
    with np.errstate(over="ignore", under="ignore"):
        exp = np.exp(scores[eligible] - peak)
    if np.any(exp == 0):
        raise ValueError("DES: selected weight is not representable as positive binary64")
    instant = np.zeros_like(scores)
    instant[eligible] = exp / math.fsum(exp)
    if np.any(instant[eligible] == 0):
        raise ValueError("DES: normalized selected weight is not representable")
    return eligible, instant


def _smooth(instant, kernel, ema):
    # One channel, with zero weights retained outside each instant set.
    frames, bands, _ = instant.shape
    radius = len(kernel) // 2
    result = np.empty_like(instant)
    for t in range(frames):
        for b in range(bands):
            left, right = max(0, b - radius), min(bands, b + radius + 1)
            local = kernel[left - b + radius:right - b + radius]
            local = local / math.fsum(local)
            row = local @ instant[t, left:right]
            if t:
                row = ema * result[t - 1, b] + (1 - ema) * row
            result[t, b] = row / math.fsum(row)
    return result


def _project(interpolated, eligible, instant):
    restricted = np.where(eligible, interpolated, 0.0)
    mass = math.fsum(restricted)
    if mass == 0:
        return instant.copy(), True
    return restricted / mass, False


def _mean(values, weights, mass):
    return math.fsum(weights * values) / mass


def _objective(values, base, theta, scale, delta):
    with np.errstate(over="ignore", invalid="ignore", under="ignore"):
        residuals = np.abs(values - theta) / scale
        if not np.isfinite(residuals).all():
            return math.inf
        inside = residuals <= delta
        losses = np.empty_like(residuals)
        u = residuals[inside]
        losses[inside] = (0.5 * u) * u
        losses[~inside] = delta * (residuals[~inside] - 0.5 * delta)
        terms = base * losses
    if not np.isfinite(terms).all():
        return math.inf
    try:
        return math.fsum(terms)
    except OverflowError:
        return math.inf


def _irls_terms(values, base, theta, scale, delta, eps):
    with np.errstate(over="ignore", under="ignore", invalid="ignore"):
        residuals = np.abs(values - theta) / scale
        if not np.isfinite(residuals).all():
            return None
        effective = base * np.minimum(1.0, delta / np.maximum(residuals, eps))
    # Underflow can yield zero weights; leave the low mass distinguishable.
    return effective, math.fsum(effective)


def _huber(values, base, initial, cfg):
    med = np.median(values)
    mad = float(np.median(np.abs(values - med)))
    scale = max(1.4826 * mad, cfg.min_scale_floor)
    first = _objective(values, base, initial, scale, cfg.huber_delta)
    trace = dict(mad=mad, scale=scale, initial=float(initial),
                 objective_initial=first if math.isfinite(first) else None,
                 objective_candidate=None, iterations=0, termination="invalid",
                 converged=False, events=[])

    def fallback(reason):
        trace["events"].extend((reason, "h3_huber_fallback_to_init"))
        return initial, trace

    def invalid(reason):
        trace["events"].append("irls_invalid_candidate")
        if trace["iterations"] == cfg.max_iters:
            trace["termination"] = "invalid_at_limit"
            trace["events"].append("irls_non_converged")
        return fallback(reason)

    if not math.isfinite(first):
        return invalid("invalid_initial_objective")

    theta = initial
    for iteration in range(1, cfg.max_iters + 1):
        trace["iterations"] = iteration
        terms = _irls_terms(values, base, theta, scale, cfg.huber_delta, cfg.den_eps)
        if terms is None:
            return invalid("invalid_residual")
        effective, mass = terms
        if not math.isfinite(mass):
            return invalid("invalid_denominator")
        if mass <= cfg.den_eps:
            return invalid("irls_fallback_zero_weight")
        if np.any(effective <= 0):
            return invalid("unrepresentable_positive_irls_weight")
        candidate = _mean(values, effective, mass)
        if not math.isfinite(candidate) or not 0 <= candidate <= 1:
            return invalid("nonfinite_candidate" if not math.isfinite(candidate)
                           else "candidate_outside_mask_range")
        if abs(candidate - theta) < cfg.conv_tol:
            trace["termination"], trace["converged"] = "tolerance", True
            break
        theta = candidate
    else:
        trace["termination"] = "iteration_limit"
        trace["events"].append("irls_non_converged")

    last = _objective(values, base, candidate, scale, cfg.huber_delta)
    if not math.isfinite(last):
        trace["termination"], trace["converged"] = "invalid", False
        if trace["events"] == ["irls_non_converged"]:
            trace["events"].clear()  # invalid() records the limit once.
        return invalid("invalid_candidate_objective")
    trace["objective_candidate"] = last
    if last < first:
        return candidate, trace
    return fallback("irls_objective_tie" if last == first else "irls_objective_worse")


def h3_des_bounded_aggregation(
    values, total_scores, *, branch, guide_ids, stage_domain, guide_domains,
    stage_aggregator, margin_comp, band_edges, band_kernel, lambda_t,
    huber=None, h3_huber_init_mode="des_weighted_mean",
):
    """Return an aggregate (2,T,F) and a synthetic diagnostic, without synthesis.

    Guide order is explicit. Scores are I3 total logits, before margin selection,
    shaped (K,2,T,B). Both inputs belong to one branch on a common synthetic grid.
    """
    if branch not in ("branch_sdv", "branch_sdi"):
        raise ValueError("branch: expected branch_sdv or branch_sdi")
    if stage_domain not in DOMAINS or stage_aggregator not in MODES:
        raise ValueError("unsupported H3 domain or aggregator")
    if h3_huber_init_mode != "des_weighted_mean":
        raise ValueError("only des_weighted_mean is enabled; subset_median_inv2 is reserved")
    if stage_aggregator == "huber_within_des":
        if type(huber) is not HuberConfig:
            raise ValueError("explicit HuberConfig required")
        if (type(huber.max_iters) is not int or huber.max_iters < 1
                or any(_finite_param(getattr(huber, key), key) <= 0 for key in
                       ("huber_delta", "min_scale_floor", "conv_tol", "den_eps"))):
            raise ValueError("Huber parameters must be positive")
    elif huber is not None:
        raise ValueError("Huber parameters are not used in linear mode")

    margin, ema = _finite_param(margin_comp, "margin_comp"), _finite_param(lambda_t, "lambda_t")
    if margin < 0 or not 0 <= ema < 1:
        raise ValueError("margin_comp >= 0 and 0 <= lambda_t < 1 required")
    values = _real_array(values, "values")
    scores = _real_array(total_scores, "total_scores")
    if values.ndim != 4 or values.shape[0] < 3 or values.shape[1] != 2 or 0 in values.shape[2:]:
        raise ValueError("values must have shape (K>=3,2,T>=1,F>=1)")
    k, _, frames, bins = values.shape
    if (not isinstance(guide_ids, (list, tuple)) or not isinstance(guide_domains, (list, tuple))
            or len(guide_ids) != k or any(not isinstance(g, str) or not g for g in guide_ids)
            or len(set(guide_ids)) != k or tuple(guide_domains) != (stage_domain,) * k):
        raise ValueError("guide IDs must be unique and domains homogeneous")
    if np.any((values < 0) | (values > 1)):
        raise ValueError("masks must be in [0,1]")
    edges = _real_array(band_edges, "band_edges")
    kernel = _real_array(band_kernel, "band_kernel")
    if (edges.ndim != 1 or len(edges) < 2 or edges[0] > 0 or edges[-1] < bins - 1
            or np.any(edges[1:] <= edges[:-1])):
        raise ValueError("band_edges must be increasing and cover all bins")
    positions = np.arange(bins)
    owners = np.minimum(np.searchsorted(edges, positions, side="right") - 1, len(edges) - 2)
    bands = len(edges) - 1
    if len(np.unique(owners)) != bands or scores.shape != (k, 2, frames, bands):
        raise ValueError("every band must own a bin and scores must have shape (K,2,T,B)")
    if (kernel.ndim != 1 or len(kernel) % 2 != 1 or kernel[len(kernel) // 2] <= 0
            or np.any(kernel < 0)):
        raise ValueError("band_kernel must be odd, nonnegative and have a positive center")
    try:
        mass = math.fsum(kernel)
    except OverflowError as exc:
        raise ValueError("band_kernel mass is not representable") from exc
    kernel = kernel / mass
    if kernel[len(kernel) // 2] == 0:
        raise ValueError("normalized band_kernel center is not representable")
    centers = edges[:-1] / 2 + edges[1:] / 2
    if (np.any(centers[1:] <= centers[:-1])
            or not np.isfinite(centers[-1] - centers[0])):
        raise ValueError("band centers must remain distinct in binary64")

    output = np.empty((2, frames, bins))
    channel_reports = {}
    for c, channel in enumerate(("L", "R")):
        instant = np.empty((frames, bands, k))
        eligible = np.empty(instant.shape, dtype=bool)
        for t in range(frames):
            for b in range(bands):
                eligible[t, b], instant[t, b] = _instant_des(scores[:, c, t, b], margin)
        smooth = _smooth(instant, kernel, ema)
        cells, counts = [], Counter()
        for t in range(frames):
            vectors = np.stack([np.interp(positions, centers, row) for row in smooth[t].T], axis=-1)
            for f, b in enumerate(owners):
                base, projection_fallback = _project(vectors[f], eligible[t, b], instant[t, b])
                active = base > 0
                data, weights = values[active, c, t, f], base[active]
                initial = _mean(data, weights, math.fsum(weights))
                cell = dict(frame=t, bin=f, band=int(b), support=np.flatnonzero(active).tolist(),
                            base_weights=base.tolist(), projection_fallback=projection_fallback,
                            route="linear_within_des")
                if projection_fallback:
                    counts["projection_fallback_to_instant_des"] += 1
                if stage_aggregator == "huber_within_des" and len(data) >= 3:
                    output[c, t, f], trace = _huber(data, weights, initial, huber)
                    cell.update(route="huber_within_des", irls=trace)
                    counts.update(trace["events"])
                else:
                    output[c, t, f] = initial
                counts[cell["route"]] += 1
                cells.append(cell)
        channel_reports[channel] = dict(
            des_eligible=eligible.tolist(), instant_weights=instant.tolist(),
            smoothed_weights=smooth.tolist(), bins=cells, counts=dict(counts))
    return output, dict(hybrid_topology=TOPOLOGY, branch=branch, stage_domain=stage_domain,
                        stage_aggregator=stage_aggregator, guide_ids=list(guide_ids),
                        smoothing_mode="causal_ema", channels=channel_reports,
                        synthesis_status="NOT_EXECUTED")
