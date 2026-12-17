"""Agregación aislada de log-ratios según C5-NÚCLEO v0.2."""
import math


def _error(code, index=None):
    result = {"status": "ERROR", "code": code}
    if index is not None:
        result["index"] = index
    return result


def aggregate_log_ratios(log_ratios, weights):
    """Devuelve el log-agregado o un error estructurado.

    Recibe listas o tuplas nativas de float en un entorno binary64 con
    redondeo al más cercano, empates al par y subnormales graduales.
    """
    if type(log_ratios) not in (list, tuple) or type(weights) not in (list, tuple):
        return _error("INVALID_INPUT_LENGTH")
    declared_count = len(log_ratios)
    if declared_count < 2 or declared_count != len(weights):
        return _error("INVALID_INPUT_LENGTH")

    active_indices = []
    for index, weight in enumerate(weights):
        if type(weight) is not float or not math.isfinite(weight) or weight < 0.0:
            return _error("INVALID_WEIGHT", index)
        if weight > 0.0:
            active_indices.append(index)
    active_count = len(active_indices)
    if not active_count:
        return _error("ZERO_WEIGHT_MASS")

    active_values = []
    for index, (value, weight) in enumerate(zip(log_ratios, weights)):
        if weight > 0.0:
            if type(value) is not float or not math.isfinite(value):
                return _error("INVALID_ACTIVE_LOG_RATIO", index)
            active_values.append(value)
        elif type(value) is not float:
            return _error("INVALID_LOG_RATIO_TYPE", index)

    first = active_values[0]
    if active_count == 1 or all(value == first for value in active_values):
        # Devolver el representante original conserva el signo de su cero.
        aggregate = first
    else:
        wmax = max(weights[index] for index in active_indices)
        scaled = []
        coefficients = []
        try:
            for index in active_indices:
                value = weights[index] / wmax
                if value == 0.0:
                    return _error("WEIGHT_PRECISION_LIMIT", index)
                if not math.isfinite(value) or not 0.0 < value <= 1.0:
                    return _error("WEIGHT_NORMALIZATION_FAILURE", index)
                scaled.append(value)

            mass = math.fsum(scaled)
            if not math.isfinite(mass) or not 1.0 <= mass <= active_count:
                return _error("WEIGHT_NORMALIZATION_FAILURE")

            for index, value in zip(active_indices, scaled):
                coefficient = value / mass
                if coefficient == 0.0:
                    return _error("WEIGHT_PRECISION_LIMIT", index)
                if not math.isfinite(coefficient) or not 0.0 < coefficient <= 1.0:
                    return _error("WEIGHT_NORMALIZATION_FAILURE", index)
                coefficients.append(coefficient)
        except ArithmeticError:
            return _error("WEIGHT_NORMALIZATION_FAILURE")

        try:
            products = []
            for coefficient, value in zip(coefficients, active_values):
                product = coefficient * value
                if not math.isfinite(product):
                    return _error("NONFINITE_AGGREGATE")
                products.append(product)
            aggregate = math.fsum(products)
        except OverflowError:
            return _error("NONFINITE_AGGREGATE")

    if not math.isfinite(aggregate):
        return _error("NONFINITE_AGGREGATE")
    if not min(active_values) <= aggregate <= max(active_values):
        return _error("NUMERIC_INVARIANT_FAIL")
    return {
        "status": "SUCCESS",
        "log_aggregate": aggregate,
        "active_count": active_count,
        "declared_count": declared_count,
    }
