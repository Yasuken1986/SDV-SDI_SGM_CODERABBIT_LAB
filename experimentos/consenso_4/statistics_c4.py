"""Numerical kernels for C4-1B (contract §§5–6)."""
from fractions import Fraction
from itertools import combinations
from math import fsum

import numpy as np


def covariance(masks, delta, floor):
    d = masks - np.mean(masks, axis=1, keepdims=True)
    # Identical inputs have zero discrepancy even when their mean rounds.
    d[np.all(masks == masks[:, :1], axis=1)] = 0
    omega = d.T @ d / len(d)
    k = len(omega)
    reg = (1 - delta) * omega + (delta * max(np.trace(omega) / k, floor) + floor) * np.eye(k)
    return omega, reg


def correlation(matrix, eps):
    diagonal = np.diag(matrix)
    if (not np.isfinite(matrix).all() or not np.array_equal(matrix, matrix.T)
            or np.any(diagonal <= 0)):
        return None
    scale = max(diagonal)
    root = np.sqrt(diagonal / scale)
    den = np.outer(root, root)
    if np.any(den <= eps):
        return None
    result = (matrix / scale) / den
    return result if np.isfinite(result).all() else None


def ess(omega, variance_tol, eps):
    if not np.any(omega):
        return None, 0.0, "zero_discrepancy_consensus"
    if min(np.diag(omega)) <= variance_tol:
        return None, None, "degenerate_variance"
    diff = correlation(omega, eps)
    if diff is None:
        return None, None, "correlation_denominator"
    try:
        eig = np.linalg.eigvalsh(diff)
    except np.linalg.LinAlgError:
        return diff, None, "eigensolver_failed"
    if not np.isfinite(eig).all() or eig[-1] <= 0:
        return diff, None, "invalid_eigenvalues"
    scaled = eig / eig[-1]
    value = fsum(scaled) ** 2 / float(scaled @ scaled)
    return diff, value, "valid"


def solve_qp(reg, prior, ids, config):
    """Return a certified candidate, or a reason to use the validated prior."""
    k = len(prior)
    qp = config["qp"]
    if (1 << k) - 1 > qp["max_active_sets"]:
        return None, "active_set_budget"
    order = sorted(range(k), key=ids.__getitem__)
    gamma, low = config["gamma_prior"], config["min_model_weight"]
    hessian = 2 * (reg + gamma * np.eye(k))
    linear = 2 * gamma * prior
    if not (np.isfinite(hessian).all() and np.isfinite(linear).all()):
        return None, "invalid_hessian"
    try:
        np.linalg.cholesky(hessian)
    except np.linalg.LinAlgError:
        return None, "non_positive_hessian"

    best = None
    for count in range(k):
        for active in combinations(order, count):
            fixed = list(active)
            free = [i for i in order if i not in active]
            n = len(free)
            system = np.ones((n + 1, n + 1))
            system[:-1, :-1] = hessian[np.ix_(free, free)]
            system[-1, -1] = 0
            w = np.full(k, low)
            rhs = np.r_[linear[free] - hessian[np.ix_(free, fixed)] @ w[fixed],
                        1 - count * low]
            try:
                solved = np.linalg.solve(system, rhs)
            except np.linalg.LinAlgError:
                continue
            w[free] = solved[:-1]
            if (not np.isfinite(solved).all() or np.any(w < low) or np.any(w > 1)
                    or abs(fsum(w) - 1) > config["sum_tol"]):
                continue
            gradient = hessian @ w - linear + solved[-1]
            mu = np.zeros(k)
            mu[fixed] = gradient[fixed]
            stationarity = np.max(np.abs(gradient - mu))
            complementarity = np.max(np.abs(mu * (w - low)))
            if (not np.isfinite(gradient).all() or min(mu) < -qp["stationarity_tol"]
                    or stationarity > qp["stationarity_tol"]
                    or complementarity > qp["complementarity_tol"]):
                continue
            objective = w @ reg @ w + gamma * np.sum((w - prior) ** 2)
            if np.isfinite(objective) and (best is None or objective < best["objective"]):
                best = dict(weights=w.tolist(), objective=float(objective),
                            active=[ids[i] for i in fixed], lambda_eq=float(solved[-1]),
                            mu=mu.tolist(), stationarity=float(stationarity),
                            complementarity=float(complementarity))
    return best, None if best is not None else "no_kkt_certificate"


def combine(mask, weights):
    """Round only once, after testing the exact binary64 sum of products."""
    represented = [Fraction(float(w)) for w in weights]
    result = np.empty(len(mask))
    for i, row in enumerate(mask):
        exact = sum(w * Fraction(float(m)) for w, m in zip(represented, row, strict=True))
        if exact < 0 or exact > 1:
            return None, (i, str(exact))
        result[i] = float(exact)
    return result, None
