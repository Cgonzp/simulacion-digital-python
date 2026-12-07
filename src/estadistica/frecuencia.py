"""
Prueba de frecuencia (χ² de uniformidad).

Divide [0, 1) en k intervalos equiprobables y contrasta si las frecuencias
observadas se ajustan a las esperadas bajo U(0,1).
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

K_DEFAULT = 10


def prueba_frecuencia(
    numeros,
    k: int = K_DEFAULT,
    alpha: float = 0.05,
) -> ResultadoPrueba:
    """
    Prueba χ² de bondad de ajuste a U(0,1) en ``k`` intervalos.

    Args:
        numeros: muestra de U(0,1).
        k: número de intervalos equiprobables (default 10).
        alpha: nivel de significancia (default 0.05).

    Returns:
        ``ResultadoPrueba`` con ``estadistico`` = χ², ``grados_libertad`` = k-1.

    Raises:
        ValueError: si ``k < 2`` o ``n < 5·k`` (frecuencia esperada < 5).
    """
    muestra = validar_muestra(numeros)
    validar_entero_positivo("k", k)
    validar_alpha(alpha)

    if k < 2:
        raise ValueError("k debe ser al menos 2.")

    n = len(muestra)
    validar_n_minimo(n, 5 * k, "Prueba de frecuencia")

    limites = np.linspace(0.0, 1.0, k + 1)
    frecuencias_observadas, _ = np.histogram(muestra, bins=limites)
    frecuencia_esperada = n / k
    frecuencias_esperadas = np.full(k, frecuencia_esperada)

    return chi_cuadrado_bondad(
        frecuencias_observadas,
        frecuencias_esperadas,
        alpha=alpha,
        nombre="Prueba de frecuencia",
        n=n,
        detalles={
            "k": k,
            "frecuencias_observadas": frecuencias_observadas.tolist(),
            "frecuencias_esperadas": frecuencias_esperadas.tolist(),
            "frecuencia_esperada_por_intervalo": frecuencia_esperada,
        },
    )
