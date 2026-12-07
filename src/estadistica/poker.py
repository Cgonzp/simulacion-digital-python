"""
Prueba de Poker para números pseudoaleatorios.

Cada número se convierte en una secuencia de ``digitos`` dígitos decimales.
Se clasifican las manos resultantes y se contrasta su frecuencia contra
la distribución teórica (dígitos iid uniformes).

Soporta ``digitos ∈ {3, 4, 5}``.
"""

from __future__ import annotations

from typing import Literal

import numpy as np

from .base import ResultadoPrueba
from .chi_cuadrado import chi_cuadrado_bondad
from .validaciones import (
    validar_alpha,
    validar_entero_positivo,
    validar_muestra,
    validar_n_minimo,
)

DigitosLiteral = Literal[3, 4, 5]

# Probabilidades teóricas para dígitos iid uniformes en 0..9.
PROBABILIDADES: dict[int, dict[str, float]] = {
    3: {
        "todos_diferentes": 0.720,
        "un_par": 0.270,
        "tercia": 0.010,
    },
    4: {
        "todos_diferentes": 0.504,
        "un_par": 0.432,
        "dos_pares": 0.027,
        "tercia": 0.036,
        "poker": 0.001,
    },
    5: {
        "todos_diferentes": 0.3024,
        "un_par": 0.5040,
        "dos_pares": 0.1080,
        "tercia": 0.0720,
        "full": 0.0090,
        "poker": 0.0045,
        "quintilla": 0.0001,
    },
}

N_MINIMO = 100
MIN_FREC_ESPERADA = 5.0


# --------------------------------------------------------------------------- #
# Clasificación genérica según el patrón de frecuencias de dígitos
# --------------------------------------------------------------------------- #

def _patron_a_categoria(patron: tuple[int, ...]) -> str:
    """
    Traduce el patrón de frecuencias (ordenado desc) a nombre de categoría.

    Ejemplos:
        >>> _patron_a_categoria((1, 1, 1, 1, 1))
        'todos_diferentes'
        >>> _patron_a_categoria((2, 1, 1, 1))
        'un_par'
        >>> _patron_a_categoria((3, 2))
        'full'
        >>> _patron_a_categoria((5,))
        'quintilla'
    """
    n = sum(patron)
    if patron == (1,) * n:
        return "todos_diferentes"
    if patron == (2,) + (1,) * (n - 2):
        return "un_par"
    if n == 4 and patron == (2, 2):
        return "dos_pares"
    if n == 5 and patron == (2, 2, 1):
        return "dos_pares"
    if patron == (3,) + (1,) * (n - 3):
        return "tercia"
    if n == 5 and patron == (3, 2):
        return "full"
    if patron == (4,) + (1,) * (n - 4):
        return "poker"
    if patron == (n,):
        return "quintilla" if n == 5 else "poker"
    raise ValueError(f"Patrón no reconocido: {patron}")


def _clasificar_mano(secuencia: str) -> str:
    """
    Clasifica una secuencia de dígitos según su patrón de frecuencias.

    Args:
        secuencia: cadena de dígitos decimales (ej. "12345").

    Returns:
        Nombre de categoría.
    """
    frecuencias = sorted(
        (secuencia.count(d) for d in set(secuencia)), reverse=True
    )
    return _patron_a_categoria(tuple(frecuencias))


def _agrupar_categorias_pequenas(
    frecuencias_observadas: dict[str, int],
    frecuencias_esperadas: dict[str, float],
    min_frec_esperada: float = MIN_FREC_ESPERADA,
) -> list[dict]:
    """
    Agrupa categorías con frecuencia esperada < ``min_frec_esperada``
    con la categoría vecina de menor probabilidad, iterando hasta que
    todas las esperadas sean >= ``min_frec_esperada``.

    Devuelve una lista de grupos con ``categorias``, ``observada`` y
    ``esperada``.
    """
    orden = list(frecuencias_observadas.keys())
    grupos = [
        {
            "categorias": [c],
            "observada": float(frecuencias_observadas[c]),
            "esperada": float(frecuencias_esperadas[c]),
        }
        for c in orden
    ]

    while len(grupos) > 1:
        idx = next(
            (i for i, g in enumerate(grupos) if g["esperada"] < min_frec_esperada),
            None,
        )
        if idx is None:
            break

        vecino = idx - 1 if idx > 0 else 1
        primero, segundo = min(idx, vecino), max(idx, vecino)

        grupos[primero]["categorias"].extend(grupos[segundo]["categorias"])
        grupos[primero]["observada"] += grupos[segundo]["observada"]
        grupos[primero]["esperada"] += grupos[segundo]["esperada"]
        del grupos[segundo]

    return grupos


# --------------------------------------------------------------------------- #
# Prueba principal
# --------------------------------------------------------------------------- #

def prueba_poker(
    numeros,
    digitos: DigitosLiteral = 5,
    alpha: float = 0.05,
    *,
    n_minimo: int = N_MINIMO,
) -> ResultadoPrueba:
    """
    Prueba de Poker con ``digitos ∈ {3, 4, 5}`` (default 5).

    Args:
        numeros: muestra de U(0,1).
        digitos: longitud de la mano (3, 4 o 5). Default 5.
        alpha: nivel de significancia.
        n_minimo: tamaño mínimo de muestra (default 100).

    Returns:
        ``ResultadoPrueba`` con χ² de las categorías (agrupadas si es
        necesario), ``grados_libertad`` = grupos - 1, y ``detalles`` con
        frecuencias por categoría y grupos usados.

    Raises:
        ValueError: si ``digitos`` no está en {3, 4, 5} o ``n < n_minimo``.
    """
    muestra = validar_muestra(numeros)
    validar_alpha(alpha)
    validar_entero_positivo("digitos", digitos)

    if digitos not in PROBABILIDADES:
        raise ValueError(
            f"digitos debe ser uno de {sorted(PROBABILIDADES)}; recibido {digitos}."
        )

    n = len(muestra)
    validar_n_minimo(n, n_minimo, "Prueba de Poker")

    probabilidades = PROBABILIDADES[digitos]
    frecuencias_observadas = dict.fromkeys(probabilidades, 0)

    escala = 10 ** digitos
    for numero in muestra:
        # int(numero * escala) puede dar escala si numero == 1.0, pero
        # validar_muestra rechaza >= 1, así que está acotado a escala - 1.
        valor = int(numero * escala) % escala
        secuencia = str(valor).zfill(digitos)
        categoria = _clasificar_mano(secuencia)
        frecuencias_observadas[categoria] += 1

    frecuencias_esperadas = {
        cat: n * p for cat, p in probabilidades.items()
    }

    grupos = _agrupar_categorias_pequenas(
        frecuencias_observadas, frecuencias_esperadas
    )

    if len(grupos) < 2:
        raise ValueError(
            "La muestra es insuficiente para realizar la prueba Poker "
            "(se requiere al menos 2 categorías tras agrupación)."
        )

    obs = np.array([g["observada"] for g in grupos], dtype=float)
    esp = np.array([g["esperada"] for g in grupos], dtype=float)

    advertencias: list[str] = []
    if len(grupos) < len(probabilidades):
        advertencias.append(
            f"Se agruparon {len(probabilidades) - len(grupos)} categorías "
            f"por frecuencia esperada insuficiente."
        )

    return chi_cuadrado_bondad(
        obs,
        esp,
        alpha=alpha,
        nombre=f"Prueba de Poker ({digitos} dígitos)",
        n=n,
        advertencias=advertencias,
        detalles={
            "digitos": digitos,
            "frecuencias_observadas": frecuencias_observadas,
            "frecuencias_esperadas": frecuencias_esperadas,
            "grupos": grupos,
            "probabilidades_teoricas": probabilidades,
        },
    )
