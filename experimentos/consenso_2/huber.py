"""Huber IRLS for five bounded masks, independently per frequency bin."""

import numpy as np

DELTA = 1.345
MAD_FACTOR = 1.4826
MAX_ITERS = 10
TOL = 1e-5
DEN_EPS = 1e-12
PRIOR = 1 / 5
COUNTERS = ("bins", "mad_zero", "sigma_floor_applied", "converged",
            "irls_fallback_zero_weight", "irls_fallback_non_finite",
            "irls_non_converged", "non_converged_kept_candidate")


def weights(distance, scale):
    # For distances <= 1, sigma >= 1 puts every sample in the quadratic region.
    cutoff = DELTA * np.minimum(scale, 1)
    return np.divide(cutoff, distance, out=np.ones_like(distance), where=distance > cutoff)


def objective(masks, theta, scale):
    """Positive rescaling of J_H per bin, for a stable strict comparison."""
    distance = np.abs(masks - theta)
    scale = np.minimum(scale, 1)
    # For sigma > 1 both candidates are entirely quadratic, so replacing
    # sigma by 1 preserves the order. Otherwise compare sigma * J_H.
    cutoff = DELTA * scale
    quadratic = distance <= cutoff
    loss = DELTA * (distance - 0.5 * cutoff)
    u = np.divide(distance, scale, out=np.zeros_like(distance), where=quadratic)
    loss[quadratic] = (0.5 * distance * u)[quadratic]
    return PRIOR * loss.sum(axis=0)


def weighted_terms(masks, theta, scale):
    effective = PRIOR * weights(np.abs(masks - theta), scale)
    return (effective * masks).sum(axis=0), effective.sum(axis=0)


def aggregate(masks, sigma_min, counters):
    """IRLS over a (models, bins) array, accumulating disjoint exit counts."""
    masks = np.asarray(masks, dtype=np.float64)
    initial = np.median(masks, axis=0)
    mad = np.median(np.abs(masks - initial), axis=0)
    estimated = MAD_FACTOR * mad
    scale = np.maximum(estimated, sigma_min)
    theta = initial.copy()
    active = np.ones(initial.shape, dtype=bool)
    counters["bins"] += initial.size
    counters["mad_zero"] += int(np.count_nonzero(mad == 0))
    counters["sigma_floor_applied"] += int(np.count_nonzero(estimated < sigma_min))

    for _ in range(MAX_ITERS):
        if not active.any():
            break
        numerator, denominator = weighted_terms(masks, theta, scale)
        bad_den = active & (~np.isfinite(denominator) | (denominator < DEN_EPS))
        active &= ~bad_den
        candidate = np.divide(numerator, denominator, out=theta.copy(), where=active)
        bad_value = active & ~np.isfinite(candidate)
        active &= ~bad_value
        failed = bad_den | bad_value
        theta[failed] = initial[failed]
        counters["irls_fallback_zero_weight"] += int(np.count_nonzero(bad_den))
        counters["irls_fallback_non_finite"] += int(np.count_nonzero(bad_value))
        converged = active & (np.abs(candidate - theta) < TOL)
        theta[active] = candidate[active]
        active &= ~converged
        counters["converged"] += int(np.count_nonzero(converged))

    counters["irls_non_converged"] += int(np.count_nonzero(active))
    theta = np.clip(theta, 0, 1)
    if active.any():
        improves = objective(masks[:, active], theta[active], scale[active]) < objective(
            masks[:, active], initial[active], scale[active])
        counters["non_converged_kept_candidate"] += int(np.count_nonzero(improves))
        theta[active] = np.where(improves, theta[active], initial[active])
    return theta
