"""Isolated evaluation of exactly two mask bins in one branch and channel."""

import json

import numpy as np

from experimentos.consenso_2 import huber, tukey

DISCRIMINANT = np.array([[0.1, 0.1], [0.9, 0.1], [0.1, 0.9], [0.9, 0.9], [0.6, 0.2]])
TRUTH = np.array([0.45, 0.55])
# Four correlated gain-like offsets and one local positive error, with no fit
# of either the data or the common IRLS floor to an estimator's result.
PERTURBATIONS = np.array([[-0.10, -0.10], [-0.05, -0.05], [0.05, 0.05], [0.10, 0.10], [0.20, 0.0]])


def weiszfeld(points, start, tol=1e-12, max_iters=10_000):
    """Minimize the sum of distances without smoothing that objective."""
    if points.shape != (5, 2) or not np.all(np.isfinite(points) & (points >= 0) & (points <= 1)):
        raise ValueError("expected five bounded two-bin masks")
    x = np.asarray(start, dtype=float)
    for steps in range(max_iters + 1):
        delta = points - x
        d = np.linalg.norm(delta, axis=1)
        keep = d > 0
        units = delta[keep] / d[keep, None]
        residual = np.linalg.norm(units.sum(axis=0))
        hits = np.count_nonzero(~keep)
        # At a data point the coincident terms have a subgradient ball
        # of radius hits. Its distance to zero is max(0, residual - hits).
        optimality = max(0., residual - hits)
        if optimality <= tol or steps == max_iters:
            return {"value": x.tolist(), "iterations": steps, "converged": bool(optimality <= tol),
                    "residual": float(optimality), "tolerance": tol}
        # Normalize scaled inverse distances; the smallest nonzero
        # distance is a common factor to keep the weights bounded.
        weights = d[keep].min() / d[keep]
        target = np.average(points[keep], axis=0, weights=weights)
        fraction = hits / residual
        next_x = np.clip((1 - fraction) * target + fraction * x, 0, 1)
        if np.array_equal(next_x, x):
            return {"value": x.tolist(), "iterations": steps, "converged": False,
                    "residual": float(optimality), "tolerance": tol}
        x = next_x


def evaluate():
    marginal = np.median(DISCRIMINANT, axis=0)
    geometric = weiszfeld(DISCRIMINANT, marginal)
    tighter = weiszfeld(DISCRIMINANT, DISCRIMINANT.mean(axis=0), tol=1e-13)
    points = TRUTH + PERTURBATIONS
    baseline = np.median(points, axis=0)
    fit = weiszfeld(points, baseline)
    estimators = {"median": baseline, "weiszfeld": np.array(fit["value"])}
    floor = 0.025
    for method in (huber, tukey):
        counters = dict.fromkeys(method.COUNTERS, 0)
        estimators[method.__name__.rsplit(".", 1)[-1]] = method.aggregate(points, floor, counters)
    return {
        "discriminant": {
            "coordinate_median": marginal.tolist(), "weiszfeld": geometric,
            "delta": (np.array(geometric["value"]) - marginal).tolist(),
            "distance": float(np.linalg.norm(geometric["value"] - marginal)),
            "geometric_cost_coordinate_median": float(np.linalg.norm(DISCRIMINANT - marginal, axis=1).sum()),
            "geometric_cost_weiszfeld": float(np.linalg.norm(DISCRIMINANT - geometric["value"], axis=1).sum()),
            "mean_start_tighter": tighter,
            "distance_between_runs": float(np.linalg.norm(np.subtract(geometric["value"], tighter["value"]))),
        },
        "utility": {
            "reference": TRUTH.tolist(), "observations": points.tolist(), "sigma_min": floor,
            "weiszfeld_diagnostic": fit,
            "methods": {name: {"value": x.tolist(), "l2_error": float(np.linalg.norm(x - TRUTH))}
                        for name, x in estimators.items()},
        },
    }


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, allow_nan=False))
