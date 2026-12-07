"""
Prueba de series (χ² de independencia entre pares consecutivos).

Divide [0, 1) en k intervalos y contrasta si los pares (X_i, X_{i+1})
se distribuyen de forma uniforme en las k² celdas.
"""

from __future__ import annotations

import numpy as np

from .base import ResultadoPrueba
from .chi_cuadrado import chi_cuadrado_bondad
from .validaciones import (
    validar_alpha,
    validar_entero_positivo,
    validar_muestra,
    validar_n_minimo,
)

K_DEFAULT = 5


def prueba_series(
    numeros,
    k: int = K_DEFAULT,
    alpha: float = 0.05,
) -> ResultadoPrueba:
    """
    Prueba χ² de independencia entre pares consecutivos.

    Args:
        numeros: muestra de U(0,1).
        k: número de intervalos por dimensión (default 5 → 25 celdas).
        alpha: nivel de significancia (default 0.05).

    Returns:
        ``ResultadoPrueba`` con ``grados_libertad`` = k² - 1.

    Raises:
        ValueError: si ``k < 2`` o ``n - 1 < 5·k²`` (frecuencia esperada < 5).
    """
    muestra = validar_muestra(numeros)
    validar_entero_positivo("k", k)
    validar_alpha(alpha)

    if k < 2:
        raise ValueError("k debe ser al menos 2.")

    n = len(muestra)
    total_pares = n - 1
    validar_n_minimo(total_pares, 5 * k * k, "Prueba de series")

    indices = np.minimum((muestra * k).astype(int), k - 1)

    frecuencias_observadas = np.zeros((k, k), dtype=int)
    for i in range(total_pares):
        frecuencias_observadas[indices[i], indices[i + 1]] += 1

    frecuencia_esperada = total_pares / (k * k)
    frecuencias_esperadas = np.full((k, k), frecuencia_esperada)

    return chi_cuadrado_bondad(
        frecuencias_observadas.flatten(),
        frecuencias_esperadas.flatten(),
        alpha=alpha,
        nombre="Prueba de series",
        n=n,
        detalles={
            "k": k,
            "total_pares": total_pares,
            "frecuencias_observadas": frecuencias_observadas.tolist(),
            "frecuencias_esperadas": frecuencias_esperadas.tolist(),
            "frecuencia_esperada_por_celda": frecuencia_esperada,
        },
    )
