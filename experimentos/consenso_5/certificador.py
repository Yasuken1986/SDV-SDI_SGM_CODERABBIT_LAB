"""C5 perfil geométrico: certificación de celda; no hace síntesis ni exporta audio."""

from fractions import Fraction
import math
import struct

import gmpy2 as mp


PRECISIONS = (128, 256, 512, 1024, 2048, 4096)
DMIN = Fraction(1, 1 << 1074)
FMAX = Fraction.from_float(float.fromhex("0x1.fffffffffffffp+1023"))
MAX_BITS = 16384
MAX_FLOAT_BITS = 0x7FEFFFFFFFFFFFFF


class CellRejected(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def _real(value, code, *, positive=False):
    if type(value) is not float or not math.isfinite(value) or (positive and value <= 0):
        raise CellRejected(code)
    return Fraction.from_float(value)


def _components(value):
    if type(value) is not complex or not (math.isfinite(value.real) and math.isfinite(value.imag)):
        raise CellRejected("nonfinite_input")
    return Fraction.from_float(value.real), Fraction.from_float(value.imag)


def _checked(value):
    if max(abs(value.numerator).bit_length(), value.denominator.bit_length()) > MAX_BITS:
        raise CellRejected("magnitude_precision_limit")
    return value


def _square_norm(value):
    re, im = _components(value)
    return _checked(re * re + im * im)


def _float_bits(bits):
    return struct.unpack(">d", struct.pack(">Q", bits))[0]


def _round_sqrt(ratio_squared):
    """Nearest binary64 to sqrt(ratio_squared); compare exact squares and ties."""
    lo, hi = 0, MAX_FLOAT_BITS
    while lo < hi:
        mid = (lo + hi + 1) // 2
        f = Fraction.from_float(_float_bits(mid))
        if _checked(f * f) <= ratio_squared:
            lo = mid
        else:
            hi = mid - 1
    a = Fraction.from_float(_float_bits(lo))
    if a * a == ratio_squared or lo == MAX_FLOAT_BITS:
        return float(a)
    b = Fraction.from_float(_float_bits(lo + 1))
    mid = (a + b) / 2
    midpoint_sq = _checked(mid * mid)
    if ratio_squared < midpoint_sq or (ratio_squared == midpoint_sq and lo % 2 == 0):
        return float(a)
    return float(b)


def _directed(precision, direction, fn, *args):
    with mp.context(precision=precision, round=direction):
        return fn(*args)


def _interval_q(q, p):
    rational = mp.mpq(q.numerator, q.denominator)
    return (_directed(p, mp.RoundDown, mp.mpfr, rational),
            _directed(p, mp.RoundUp, mp.mpfr, rational))


def _interval_unary(fn, interval, p):
    return (_directed(p, mp.RoundDown, fn, interval[0]),
            _directed(p, mp.RoundUp, fn, interval[1]))


def _add(a, b, p):
    return (_directed(p, mp.RoundDown, lambda x, y: x + y, a[0], b[0]),
            _directed(p, mp.RoundUp, lambda x, y: x + y, a[1], b[1]))


def _sub(a, b, p):
    return (_directed(p, mp.RoundDown, lambda x, y: x - y, a[0], b[1]),
            _directed(p, mp.RoundUp, lambda x, y: x - y, a[1], b[0]))


def _mul(a, b, p):
    lower = [_directed(p, mp.RoundDown, lambda x, y: x * y, x, y) for x in a for y in b]
    upper = [_directed(p, mp.RoundUp, lambda x, y: x * y, x, y) for x in a for y in b]
    return min(lower), max(upper)


def _divide_positive(a, b, p):
    lower = [_directed(p, mp.RoundDown, lambda x, y: x / y, x, y) for x in a for y in b]
    upper = [_directed(p, mp.RoundUp, lambda x, y: x / y, x, y) for x in a for y in b]
    return min(lower), max(upper)


def _float_nearest(x):
    with mp.context(precision=53, round=mp.RoundToNearest):
        return float(x)


def _equal_ratio(q2, cap):
    if q2 < DMIN * DMIN:
        raise CellRejected("log_gain_below_range")
    if q2 > FMAX * FMAX:
        raise CellRejected("log_gain_above_range")
    cap2 = cap * cap
    return _round_sqrt(q2), _round_sqrt(min(q2, cap2))


def budget(scopes):
    """Reserve declared model/cell work without discounting inactive weights."""
    if type(scopes) not in (tuple, list) or not scopes:
        raise CellRejected("invalid_synthesis_configuration")
    cells = pairs = 0
    for size, guides in scopes:
        if type(size) is not int or size < 0 or type(guides) is not int or not 2 <= guides <= 64:
            raise CellRejected("log_synthesis_resource_limit")
        cells += size
        pairs += size * guides
    if cells > 2**27 or pairs > 2**29:
        raise CellRejected("log_synthesis_resource_limit")
    return {"planned_cells": cells, "planned_guide_cells": pairs, "interval_units": 6*(pairs+cells),
            "exact_comparisons": pairs+70*cells}


def _certify_cell(mix, guides, weights, *, num_eps, den_eps_amp, mix_energy_floor, Mmax):
    """Return certified gain for one binary64 complex cell or raise CellRejected.

    Immutable inputs; zero-weight guides are not inspected in the cell.
    Normal gain uses an algebraic certificate or MPFR intervals with directed bounds.
    """
    n_eps = _real(num_eps, "invalid_synthesis_configuration", positive=True)
    d_eps = _real(den_eps_amp, "invalid_synthesis_configuration", positive=True)
    floor = _real(mix_energy_floor, "invalid_synthesis_configuration", positive=True)
    cap = _real(Mmax, "invalid_synthesis_configuration", positive=True)
    if cap < 1:
        raise CellRejected("invalid_synthesis_configuration")
    if (type(guides) not in (tuple, list) or type(weights) not in (tuple, list)
            or len(guides) != len(weights) or not 2 <= len(guides) <= 64):
        raise CellRejected("invalid_cell_structure")
    ws = [_real(w, "invalid_weights") for w in weights]
    if any(w < 0 for w in ws) or not any(ws):
        raise CellRejected("invalid_weights")
    energy = _square_norm(mix)
    active = [(w, _square_norm(s)) for w, s in zip(ws, guides) if w > 0]
    if energy > FMAX:
        raise CellRejected("energy_out_of_range")
    if energy <= floor:
        return {"status": "fallback", "reason": "low_energy_zero_output", "gain": None,
                "retirement": complex(0., 0.)}
    d2 = max(energy, d_eps * d_eps)
    numerators = [max(s2, n_eps * n_eps) for _, s2 in active]
    q2 = [_checked(n / d2) for n in numerators]
    if all(v == q2[0] for v in q2):
        uncut, clipped = _equal_ratio(q2[0], cap)
        return {"status": "normal", "gain": clipped, "gain_unclipped": uncut,
                "certificate": "exact_equal_ratios", "precision_bits": None}

    for p in PRECISIONS:
        denom = _interval_unary(mp.log, _interval_unary(mp.sqrt, _interval_q(d2, p), p), p)
        mass = _interval_q(sum((w for w, _ in active), Fraction()), p)
        total = _interval_q(Fraction(), p)
        for (w, _), n2 in zip(active, numerators):
            logn = _interval_unary(mp.log, _interval_unary(mp.sqrt, _interval_q(n2, p), p), p)
            total = _add(total, _mul(_interval_q(w, p), _sub(logn, denom, p), p), p)
        level = _divide_positive(total, mass, p)
        minimum = _interval_unary(mp.log, _interval_q(DMIN, p), p)
        maximum = _interval_unary(mp.log, _interval_q(FMAX, p), p)
        if level[1] < minimum[0]:
            raise CellRejected("log_gain_below_range")
        if level[0] > maximum[1]:
            raise CellRejected("log_gain_above_range")
        if level[0] < minimum[1] or level[1] > maximum[0]:
            continue
        gain = _interval_unary(mp.exp, level, p)
        capped = min(gain[0], mp.mpfr(Mmax)), min(gain[1], mp.mpfr(Mmax))
        a, b = map(_float_nearest, gain)
        c, d = map(_float_nearest, capped)
        if a == b and c == d and math.isfinite(a) and a > 0:
            return {"status": "normal", "gain": c, "gain_unclipped": a,
                    "certificate": "mpfr_outward_interval", "precision_bits": p}
    raise CellRejected("magnitude_precision_limit")


def certify_cell(mix, guides, weights, *, num_eps, den_eps_amp, mix_energy_floor, Mmax):
    """Report allocation exhaustion separately from a numerical precision limit."""
    try:
        return _certify_cell(mix, guides, weights, num_eps=num_eps, den_eps_amp=den_eps_amp,
                             mix_energy_floor=mix_energy_floor, Mmax=Mmax)
    except MemoryError as exc:
        raise CellRejected("log_synthesis_resource_exhausted") from exc


def certified_retirement(mix, gain):
    """Exact product range check and componentwise binary64 rounding for one cell."""
    re, im = _components(mix)
    g = _real(gain, "invalid_synthesis_configuration", positive=True)
    out = []
    for value, original in ((re, mix.real), (im, mix.imag)):
        product = _checked(value * g)
        if abs(product) > FMAX:
            raise CellRejected("spectral_product_out_of_range")
        out.append(math.copysign(float(product), original))
    return complex(*out)
