"""C2 v0.1: consenso sobre máscaras projected_real ya extraídas, sin audio."""
from collections import Counter
import math

import numpy as np

if __package__:
    from .adaptador_mascaras import admitir_mascaras
    from .coordinador_mix import coordinar_mix
    from .mediana_mascaras import mediana_mascaras
else:
    from adaptador_mascaras import admitir_mascaras
    from coordinador_mix import coordinar_mix
    from mediana_mascaras import mediana_mascaras

_TRIM = ("trimmed_mean", "winsorized_mean")
_IRLS = ("huber_irls", "tukey_biweight_irls")


def _config(method, params, k):
    if not isinstance(method, str) or not isinstance(params, dict):
        raise ValueError("params")
    if method == "median":
        required = set()
    elif method in _TRIM:
        required = {"p_low", "p_high"}
    elif method in _IRLS:
        required = {"delta" if method == "huber_irls" else "c_T",
                    "sigma_min", "max_iters", "tol", "den_eps"}
    else:
        raise ValueError("robust_method")
    if set(params) != required:
        raise ValueError("parameter_keys")
    if method == "tukey_biweight_irls" and k < 4:
        raise ValueError("insufficient_k_for_tukey")
    if method in _TRIM:
        lo, hi = params["p_low"], params["p_high"]
        if any(type(p) is not int or p < 0 for p in (lo, hi)) or k - lo - hi < 2:
            raise ValueError("invalid_trim_counts")
    if method in _IRLS:
        if type(params["max_iters"]) is not int or params["max_iters"] < 1:
            raise ValueError("max_iters")
        for key in sorted(required - {"max_iters"}):
            value = params[key]
            if type(value) not in (int, float) or value <= 0:
                raise ValueError(key)
            try:
                finite = math.isfinite(value)
            except OverflowError:
                finite = False
            if not finite:
                raise ValueError(key)


def _weights(residual, threshold, huber):
    weights = np.ones_like(residual)
    if huber:
        outside = residual > threshold
        weights[outside] = threshold / residual[outside]
    else:
        inside = residual < threshold
        weights[~inside] = 0
        weights[inside] = (1 - (residual[inside] / threshold)**2)**2
    return weights


def _objective(values, candidate, scale, threshold, huber):
    residual = np.abs(values - candidate) / scale
    if not np.isfinite(residual).all():
        return np.nan
    if huber:
        inside = residual <= threshold
        loss = np.empty_like(residual)
        loss[inside] = (residual[inside] / 2) * residual[inside]
        loss[~inside] = threshold * (residual[~inside] - threshold / 2)
    else:
        # Tukey loss divided by the common positive c_T²/6.
        q = np.ones_like(residual)
        inside = residual < threshold
        q[inside] = (residual[inside] / threshold)**2
        loss = q * (3 - q * (3 - q))
    return np.mean(loss)


def _update(values, weights, mass):
    return np.sum(weights * values) / mass


def _irls_cell(values, initial, scale, method, params):
    huber = method == "huber_irls"
    threshold = params["delta" if huber else "c_T"]
    theta = initial
    with np.errstate(over="ignore", under="ignore", invalid="ignore", divide="ignore"):
        for iteration in range(1, params["max_iters"] + 1):
            residual = np.abs(values - theta) / scale
            if not np.isfinite(residual).all():
                return None, "invalid_intermediate", iteration
            weights = _weights(residual, threshold, huber) / len(values)
            mass = np.sum(weights)
            if not np.isfinite(weights).all() or not np.isfinite(mass):
                return None, "invalid_intermediate", iteration
            if mass <= params["den_eps"]:
                reason = "all_weights_zero" if not np.any(weights) else "denominator_insufficient"
                return initial, reason, iteration
            candidate = _update(values, weights, mass)
            if not np.isfinite(candidate):
                if iteration == params["max_iters"]:
                    return initial, "last_iterate_nonfinite", iteration
                return None, "invalid_intermediate", iteration
            if abs(candidate - theta) < params["tol"]:
                return candidate, "converged", iteration
            theta = candidate

        # I2 §6.3.A.3 limits this bound to the finite nonconvergent candidate.
        candidate = np.clip(theta, 0, 1)
        first = _objective(values, initial, scale, threshold, huber)
        last = _objective(values, candidate, scale, threshold, huber)
        if not np.isfinite(first) or not np.isfinite(last):
            return None, "invalid_objective", iteration
        if last == first and not huber:
            return None, "tukey_objective_tie", iteration
        if last < first:
            reason = "non_converged_candidate_bounded" if theta != candidate else "non_converged_candidate"
            return candidate, reason, iteration
        return initial, "non_converged_initial", iteration


def consensuar_rama(contexto, guias, *, fusion_domain, robust_method, params):
    """Return (mask, report), reusing strict synthetic admission."""
    if not isinstance(contexto, dict):
        raise ValueError("context_fields")
    if fusion_domain != "mask_stft" or contexto.get("mask_extraction_mode") != "projected_real":
        raise ValueError("requires_mask_stft_projected_real")
    stack, report = admitir_mascaras(contexto, guias)
    report.update(fusion_domain=fusion_domain, robust_method=robust_method,
                  admission_status=report["status"], consensus_execution_status="BLOCKED",
                  irls_convergence_status=None)
    if stack is None:
        return None, report
    try:
        _config(robust_method, params, len(stack))
    except ValueError as exc:
        report.update(status="BLOCKED", reason=str(exc))
        return None, report
    uses_irls = robust_method in _IRLS
    report["parameters"] = params.copy()
    if robust_method in _IRLS:
        params = {key: value if key == "max_iters" else float(value)
                  for key, value in params.items()}
    if robust_method == "median":
        result = mediana_mascaras(stack)
    elif robust_method in _TRIM:
        values = np.sort(stack.astype(np.result_type(stack.dtype, np.float64)), axis=0)
        lo, hi = params["p_low"], len(values) - params["p_high"]
        core = values[lo:hi]
        if robust_method == "trimmed_mean":
            result = core.mean(axis=0)
        else:
            result = (core.sum(axis=0) + lo * core[0] + (len(values) - hi) * core[-1]) / len(values)
    else:
        values = np.sort(stack.astype(np.result_type(stack.dtype, np.float64)), axis=0)
        initial = mediana_mascaras(values)
        result = np.empty_like(initial)
        # The deviations of each cell are reduced over the model axis only.
        mad = mediana_mascaras(np.abs(values - initial))
        scales = np.maximum(1.4826 * mad, params["sigma_min"])
        counts = Counter()
        events = []
        report.update(irls_counts=counts, irls_events=events, prior="uniform_1_over_k",
                      irls_fallback_zero_weight=0, irls_non_converged=0)
        for channel, frame, bin_index in np.ndindex(initial.shape):
            idx = (channel, frame, bin_index)
            output, reason, iterations = _irls_cell(
                values[(slice(None), *idx)], initial[idx], scales[idx], robust_method, params)
            counts[reason] += 1
            if reason in ("all_weights_zero", "denominator_insufficient"):
                report["irls_fallback_zero_weight"] += 1
            if reason.startswith("non_converged_") or reason in (
                "last_iterate_nonfinite", "tukey_objective_tie", "invalid_objective",
            ):
                report["irls_non_converged"] += 1
            if reason != "converged":
                events.append(dict(channel=("L", "R")[channel], frame=frame, bin=bin_index,
                                   iterations=iterations, reason=reason,
                                   mad_zero=bool(mad[idx] == 0), converged=False))
            if output is None:
                report.update(status="BLOCKED", reason=reason)
                return None, report
            result[idx] = output
    if not np.isfinite(result).all() or np.any((result < 0) | (result > 1)):
        report.update(status="BLOCKED", reason="invalid_output")
        return None, report
    report["consensus_execution_status"] = "COMPLETED"
    if uses_irls:
        report["irls_convergence_status"] = (
            "FULL_CONVERGENCE" if counts["converged"] == result.size else "PARTIAL_FALLBACK"
        )
    else:
        report["irls_convergence_status"] = "NOT_APPLICABLE"
    return result, report


def coordinar_ramas(sdv, sdi):
    """Reuse the declared Mix identity check without combining branch masks."""
    return coordinar_mix(sdv, sdi)
