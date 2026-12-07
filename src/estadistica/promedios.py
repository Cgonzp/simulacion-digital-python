"""
Prueba de promedios (Z bilateral sobre la media).

H0: μ = 0.5  (la media poblacional de U(0,1) es 0.5)
H1: μ ≠ 0.5

Usa la varianza teórica de U(0,1) = 1/12. Requiere n grande (TCL).
"""

from __future__ import annotations

import numpy as np
from scipy import stats

from .base import ResultadoPrueba, construir_resultado
from .validaciones import validar_alpha, validar_muestra, validar_n_minimo

N_MINIMO = 30
VARIANZA_TEORICA = 1 / 12


def prueba_promedios(
    numeros,
    alpha: float = 0.05,
    *,
    n_minimo: int = N_MINIMO,
) -> ResultadoPrueba:
    """
    Realiza la prueba Z bilateral de la media bajo H0: μ = 0.5.

    Args:
        numeros: muestra de U(0,1).
        alpha: nivel de significancia (default 0.05).
        n_minimo: tamaño mínimo de muestra para aplicar el TCL (default 30).

    Returns:
        ``ResultadoPrueba`` con ``estadistico`` = Z, ``valor_critico`` = z_{1-α/2}.

    Raises:
        TypeError: si ``numeros`` no es numérico.
        ValueError: si la muestra está vacía, fuera de rango, o n < n_minimo.
    """
    muestra = validar_muestra(numeros)
    validar_alpha(alpha)

    n = len(muestra)
    validar_n_minimo(n, n_minimo, "Prueba de promedios")

    media = float(np.mean(muestra))
    error_estandar = float(np.sqrt(VARIANZA_TEORICA / n))

    estadistico_z = (media - 0.5) / error_estandar
    valor_p = float(2 * stats.norm.sf(abs(estadistico_z)))

    z_critico = float(stats.norm.ppf(1 - alpha / 2))
    limite_inferior = media - z_critico * error_estandar
    limite_superior = media + z_critico * error_estandar

    return construir_resultado(
        nombre="Prueba de promedios",
        estadistico=estadistico_z,
        valor_p=valor_p,
        alpha=alpha,
        valor_critico=z_critico,
        n=n,
        detalles={
            "media": media,
            "media_esperada": 0.5,
            "varianza_teorica": VARIANZA_TEORICA,
            "error_estandar": error_estandar,
            "intervalo_confianza": (float(limite_inferior), float(limite_superior)),
        },
    )
