"""C2_MEDIAN_MASK_KERNEL — SYNTHETIC PILOT."""

import numpy as np


def mediana_mascaras(mascaras: np.ndarray) -> np.ndarray:
    """Return the pointwise median of a real array shaped (K, 2, T, F).

    K must be at least 3 and T and F must be nonempty. Call once per branch.
    The result does not share storage with the input. Odd K preserves dtype;
    even K computes the central mean in float64 or the wider input dtype.
    """
    if not isinstance(mascaras, np.ndarray) or np.ma.isMaskedArray(mascaras):
        raise TypeError("Se requiere un ndarray de NumPy sin máscara de datos")
    valores = np.asarray(mascaras)
    if valores.ndim != 4 or valores.shape[1] != 2 or 0 in valores.shape[2:]:
        raise ValueError("Se requiere la forma (K, 2, T, F) con T y F positivos")
    k = valores.shape[0]
    if k < 3:
        raise ValueError("Se requieren al menos 3 estimaciones (K >= 3)")
    if valores.dtype.kind not in "iuf":
        raise TypeError("Las máscaras deben contener números reales")
    if not np.isfinite(valores).all():
        raise ValueError("Las máscaras deben contener valores finitos")
    if np.any(valores < 0) or np.any(valores > 1):
        raise ValueError("Las máscaras deben estar en [0, 1]")

    ordenadas = np.sort(valores, axis=0)
    centro = k // 2
    if k % 2:
        return ordenadas[centro].copy()
    dtype = np.result_type(valores.dtype, np.float64)
    return ordenadas[centro - 1:centro + 1].mean(axis=0, dtype=dtype)
