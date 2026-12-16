"""Tukey biweight IRLS for five bounded masks, independently per bin."""

import numpy as np

C = 4.685
MAD_FACTOR = 1.4826
MAX_ITERS = 10
TOL = 1e-5
DEN_EPS = 1e-12
PRIOR = 1 / 5
COUNTERS = ("bins", "mad_zero", "sigma_floor_applied", "converged",
            "irls_fallback_zero_weight", "irls_fallback_non_finite",
            "irls_non_converged", "non_converged_kept_candidate")


def _ratio(distance, scale):
    # For bounded masks sigma >= 1 puts every distance inside the cutoff.
    inside = distance < C * np.minimum(scale, 1)
    return np.divide(distance, scale, out=np.full_like(distance, C), where=inside) / C


def weights(distance, scale):
    return (1 - _ratio(distance, scale)**2)**2


def objective(masks, theta, scale):
    """Equivalent ordering to Tukey's loss at a fixed scale in each bin."""
    distance = np.abs(masks - theta)
    z2 = _ratio(distance, scale)**2
    # Expand 1 - (1-z²)³ to avoid cancellation. At large scales compare
    # (C*sigma)² times that expression without forming the large product.
    squared = np.where(scale > 1, distance**2, z2)
    return PRIOR * (squared * (3 - 3*z2 + z2*z2)).sum(axis=0)


def weighted_terms(masks, theta, scale):
    effective = PRIOR * weights(np.abs(masks - theta), scale)
    return (effective * masks).sum(axis=0), effective.sum(axis=0)


def aggregate(masks, sigma_min, counters):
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
