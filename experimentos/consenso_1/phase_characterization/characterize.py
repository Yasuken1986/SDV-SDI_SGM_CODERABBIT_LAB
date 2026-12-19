"""Synthetic-only phase diagnostics. No audio or C1 engine dependencies."""

import itertools
import math
from dataclasses import dataclass
from numbers import Real

import numpy as np

WEIGHT_SUM_TOL = 1e-12  # Match C1 static weight validation; do not renormalize.
ROUNDING_LIMIT = 8 * math.ulp(1.0)


@dataclass
class Diagnostics:
    ratio: np.ndarray  # (L/R, frame, bin); NaN for zero weighted mass
    contributors: np.ndarray  # Nonzero guides with positive weights
    supported_contributors: np.ndarray  # Contributors above the experimental floor
    pairs: tuple[tuple[int, int], ...]
    gamma: np.ndarray  # (pair, L/R, frame, bin); NaN outside pair support


def _bounded(value, lower):
    if not math.isfinite(value) or not lower - ROUNDING_LIMIT <= value <= 1 + ROUNDING_LIMIT:
        raise ArithmeticError("phase metric outside its numerical range")
    return min(1.0, max(lower, value))


def _weights(k, scheme, weights):
    if scheme == "arithmetic" and weights is None:
        return (1 / k,) * k
    if scheme != "static" or weights is None:
        raise ValueError("use arithmetic without weights or static with an explicit vector")
    raw = tuple(weights)
    if len(raw) != k:
        raise ValueError("static weights must match K")
    if any(isinstance(w, (bool, np.bool_)) or not isinstance(w, Real) or not 0 <= w <= 1
           for w in raw):
        raise ValueError("weights must be real, finite and in [0,1]")
    parsed = tuple(map(float, raw))
    if abs(math.fsum(parsed) - 1.0) > WEIGHT_SUM_TOL:
        raise ValueError("static weights must sum to one")
    return parsed


def _parts(z):
    """Represent Cartesian components as (x, y) * 2**exponent."""
    x, y = float(z.real), float(z.imag)
    scale = max(abs(x), abs(y))
    if not scale:
        return None
    _, exponent = math.frexp(scale)
    return math.ldexp(x, -exponent), math.ldexp(y, -exponent), exponent


def _above_floor(parts, floor):
    if parts is None:
        return False
    if floor == 0:
        return True
    x, y, exponent = parts
    m, e = math.frexp(math.hypot(x, y))
    fm, fe = math.frexp(floor)
    return (e + exponent, m) > (fe, fm)


def _ratio(weighted):
    if not weighted:
        return math.nan
    exponent = max(e for _, _, e in weighted)
    scaled = [(math.ldexp(x, e - exponent), math.ldexp(y, e - exponent))
              for x, y, e in weighted]
    numerator = math.hypot(math.fsum(x for x, _ in scaled),
                           math.fsum(y for _, y in scaled))
    denominator = math.fsum(math.hypot(x, y) for x, y in scaled)
    return _bounded(numerator / denominator, 0.0)


def characterize(guides, *, scheme="arithmetic", weights=None, amplitude_floor=0.0,
                 include_zero_weight_pairs=False):
    """Measure R and gamma over finite complex128 (K, 2, T, F) synthetic fixtures.

    The floor gates pair support and its count only; R always uses the original
    positive weights and has no floor. A pair needs both magnitudes > floor.
    """
    z = np.asarray(guides)
    if (z.dtype != np.dtype("complex128") or z.ndim != 4 or z.shape[1] != 2
            or z.shape[0] not in (2, 3, 4) or not all(z.shape[2:])
            or not np.isfinite(z).all()):
        raise ValueError("expected finite complex128 with shape (K=2..4, 2, T>0, F>0)")
    if (not isinstance(amplitude_floor, Real) or isinstance(amplitude_floor, (bool, np.bool_))
            or not math.isfinite(amplitude_floor) or amplitude_floor < 0):
        raise ValueError("experimental amplitude floor must be finite and nonnegative")
    weight_parts = [math.frexp(w) for w in _weights(z.shape[0], scheme, weights)]
    active = [i for i, (w, _) in enumerate(weight_parts) if w]
    pairs = tuple(itertools.combinations(range(z.shape[0]) if include_zero_weight_pairs else active, 2))
    shape = z.shape[1:]
    ratio = np.empty(shape)
    contributors = np.empty(shape, dtype=np.int64)
    supported_contributors = np.empty_like(contributors)
    gamma = np.full((len(pairs), *shape), np.nan)
    for cell in np.ndindex(shape):
        parts = [_parts(z[i, *cell]) for i in range(z.shape[0])]
        support = [_above_floor(p, amplitude_floor) for p in parts]
        weighted = []
        for i in active:
            if parts[i] is not None:
                x, y, e = parts[i]
                w, we = weight_parts[i]
                weighted.append((w * x, w * y, e + we))
        ratio[cell] = _ratio(weighted)
        contributors[cell] = len(weighted)
        supported_contributors[cell] = sum(support[i] for i in active)
        for n, (i, j) in enumerate(pairs):
            if support[i] and support[j]:
                x, y, _ = parts[i]
                u, v, _ = parts[j]
                gamma[n, *cell] = _bounded(
                    math.fsum((x * u, y * v)) / (math.hypot(x, y) * math.hypot(u, v)), -1.0)
    return Diagnostics(ratio, contributors, supported_contributors, pairs, gamma)
