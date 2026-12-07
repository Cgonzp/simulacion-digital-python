"""
Prueba Kolmogorov-Smirnov contra U(0,1).

H0: la muestra sigue U(0,1).
H1: la muestra no sigue U(0,1).

Usa ``scipy.stats.kstest`` para el estadístico y el p-valor exacto.
El estadístico D y el p-valor provienen de la MISMA llamada a ``kstest``,
evitando la inconsistencia de recalcular D a mano.
"""

from __future__ import annotations

import numpy as np
from scipy import stats

from .base import ResultadoPrueba, construir_resultado
from .validaciones import validar_alpha, validar_muestra, validar_n_minimo

N_MINIMO = 30


def prueba_kolmogorov_smirnov(
    numeros,
    alpha: float = 0.05,
    *,
    n_minimo: int = N_MINIMO,
) -> ResultadoPrueba:
    """
    Prueba KS bilateral contra U(0,1).

    Args:
        numeros: muestra de U(0,1).
        alpha: nivel de significancia (default 0.05).
        n_minimo: mínimo de observaciones para fiabilidad (default 30).

    Returns:
        ``ResultadoPrueba`` con ``estadistico`` = D, ``valor_critico`` =
        cuantil ``1-α`` de la distribución KS exacta.

    Raises:
        ValueError: si ``n < n_minimo``.
    """
    muestra = validar_muestra(numeros)
    validar_alpha(alpha)

    n = len(muestra)
    validar_n_minimo(n, n_minimo, "Kolmogorov-Smirnov")

    muestra_ordenada = np.sort(muestra)
    indices = np.arange(1, n + 1)

    d_mas = float(np.max(indices / n - muestra_ordenada))
    d_menos = float(np.max(muestra_ordenada - (indices - 1) / n))

    prueba = stats.kstest(
        muestra, "uniform", alternative="two-sided", method="auto"
    )
    estadistico_d = float(prueba.statistic)
    valor_p = float(prueba.pvalue)

    d_critico = float(stats.kstwo.ppf(1 - alpha, n))

    advertencias: list[str] = []
    if n < 100:
        advertencias.append(
            "Con n < 100 la prueba KS tiene poca potencia; "
            "interpretar con cautela."
        )

    return construir_resultado(
        nombre="Kolmogorov-Smirnov",
        estadistico=estadistico_d,
        valor_p=valor_p,
        alpha=alpha,
        valor_critico=d_critico,
        n=n,
        advertencias=advertencias,
        detalles={
            "d_mas": d_mas,
            "d_menos": d_menos,
        },
    )
