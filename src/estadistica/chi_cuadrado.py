"""
Helper de χ² de bondad de ajuste.

Centraliza el cálculo que frecuencia, series y poker comparten, para evitar
duplicación y garantizar consistencia en las decisiones PASA/FALLA.
"""

from __future__ import annotations

import numpy as np
from scipy import stats

from .base import ResultadoPrueba, construir_resultado


def chi_cuadrado_bondad(
    frec_observadas,
    frec_esperadas,
    alpha: float,
    *,
    nombre: str,
    n: int | None = None,
    advertencias: list[str] | None = None,
    detalles: dict | None = None,
) -> ResultadoPrueba:
    """
    Ejecuta el contraste χ² de bondad de ajuste.

    Args:
        frec_observadas: frecuencias observadas (array 1-D).
        frec_esperadas: frecuencias esperadas (misma longitud). Cada valor
            debe ser ``>= 5`` para que la aproximación χ² sea válida; si no
            lo es, se añade una advertencia (no se lanza excepción).
        alpha: nivel de significancia.
        nombre: nombre legible de la prueba.
        n: tamaño de muestra (opcional, para el reporte).
        advertencias: advertencias iniciales a propagar.
        detalles: campos específicos de la prueba a incluir en ``resultado``.

    Returns:
        ``ResultadoPrueba`` con ``estadistico`` = χ², ``grados_libertad`` =
        ``len(frec) - 1``, ``valor_critico`` = χ² crítico.
    """
    obs = np.asarray(frec_observadas, dtype=float)
    esp = np.asarray(frec_esperadas, dtype=float)

    if obs.shape != esp.shape:
        raise ValueError("Las frecuencias observadas y esperadas deben tener la misma forma.")
    if obs.size < 2:
        raise ValueError("Se requieren al menos 2 categorías para el contraste χ².")

    advertencias_acumuladas = list(advertencias) if advertencias else []
    if np.any(esp < 5):
        advertencias_acumuladas.append(
            "Alguna frecuencia esperada es menor que 5: la aproximación χ² "
            "puede no ser fiable."
        )

    estadistico, valor_p = stats.chisquare(f_obs=obs, f_exp=esp)
    grados_libertad = obs.size - 1
    chi_critico = float(stats.chi2.ppf(1 - alpha, grados_libertad))

    return construir_resultado(
        nombre=nombre,
        estadistico=float(estadistico),
        valor_p=float(valor_p),
        alpha=alpha,
        valor_critico=chi_critico,
        n=n,
        grados_libertad=grados_libertad,
        advertencias=advertencias_acumuladas,
        detalles=detalles,
    )
