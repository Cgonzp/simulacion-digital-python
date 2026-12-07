"""
Validaciones de entrada y diagnóstico de calidad de muestra.

Este módulo es puro: no depende de Streamlit. Las funciones ``validar_*``
lanzan excepciones; las funciones ``verificar_*`` devuelven diagnósticos.
"""

from __future__ import annotations

from numbers import Integral

import numpy as np

# --------------------------------------------------------------------------- #
# Validaciones estrictas (lanzan excepción si fallan)
# --------------------------------------------------------------------------- #

def validar_muestra(numeros) -> np.ndarray:
    """
    Valida que ``numeros`` sea una muestra unidimensional en ``[0, 1)``.

    Comprueba:
      - Es convertible a ``np.ndarray`` de tipo ``float``.
      - Tiene una dimensión (``ndim == 1``).
      - No está vacía.
      - Todos los valores son finitos.
      - Todos los valores están en ``[0, 1)``.

    Returns:
        ``np.ndarray`` de tipo ``float``.

    Raises:
        TypeError: si no se puede convertir a float.
        ValueError: si falla alguna comprobación estructural.
    """
    try:
        muestra = np.asarray(numeros, dtype=float)
    except (TypeError, ValueError) as exc:
        raise TypeError("La muestra debe contener únicamente números.") from exc

    if muestra.ndim != 1:
        raise ValueError("La muestra debe ser un arreglo unidimensional.")
    if muestra.size == 0:
        raise ValueError("La muestra no puede estar vacía.")
    if not np.all(np.isfinite(muestra)):
        raise ValueError("La muestra contiene valores no finitos.")
    if np.any(muestra < 0) or np.any(muestra >= 1):
        raise ValueError("Todos los valores deben pertenecer al intervalo [0, 1).")

    return muestra


def validar_alpha(alpha: float) -> None:
    """
    Valida el nivel de significancia.

    Requiere ``0 < alpha < 1`` y que sea finito.

    Raises:
        TypeError: si no es numérico.
        ValueError: si está fuera de ``(0, 1)`` o no es finito.
    """
    if isinstance(alpha, bool) or not isinstance(
        alpha, (int, float, np.integer, np.floating)
    ):
        raise TypeError("alpha debe ser un número.")
    if not np.isfinite(alpha) or not 0 < alpha < 1:
        raise ValueError("alpha debe estar entre 0 y 1, sin incluirlos.")


def validar_entero_positivo(nombre: str, valor: int) -> None:
    """
    Valida que ``valor`` sea un entero estrictamente positivo.

    Acepta ``numpy.integer``; rechaza ``bool``.

    Raises:
        TypeError: si no es entero.
        ValueError: si ``valor <= 0``.
    """
    if isinstance(valor, bool) or not isinstance(valor, Integral):
        raise TypeError(f"{nombre} debe ser un número entero.")
    if valor <= 0:
        raise ValueError(f"{nombre} debe ser mayor que cero.")


def validar_n_minimo(n: int, minimo: int, nombre_prueba: str) -> None:
    """
    Valida que el tamaño de muestra ``n`` alcance el mínimo para la prueba.

    Raises:
        ValueError: si ``n < minimo``.
    """
    if n < minimo:
        raise ValueError(
            f"{nombre_prueba} requiere al menos {minimo} observaciones "
            f"(recibidas {n})."
        )


# --------------------------------------------------------------------------- #
# Diagnóstico de calidad (no lanza excepción, devuelve dict)
# --------------------------------------------------------------------------- #

def verificar_calidad_muestra(
    numeros,
    n_solicitado: int,
    periodo_max: int,
) -> dict:
    """
    Diagnóstico heurístico de la calidad operativa de una muestra.

    La clasificación ALTA/MEDIA/BAJA es heurística y **no** constituye una
    medida estadística formal de aleatoriedad. Sirve para avisar al usuario
    de situaciones problemáticas (muestra truncada, período agotado, etc.).

    Args:
        numeros: muestra generada.
        n_solicitado: cantidad pedida al generador (>= 0).
        periodo_max: período del generador (>= 0). ``0`` indica desconocido.

    Returns:
        dict con ``n_solicitado``, ``n_generado``, ``periodo_max``,
        ``ratio_periodo``, ``advertencias`` y ``calidad``.

    Raises:
        TypeError: si ``n_solicitado`` o ``periodo_max`` no son enteros.
        ValueError: si son negativos.
    """
    if isinstance(n_solicitado, bool) or not isinstance(n_solicitado, Integral):
        raise TypeError("n_solicitado debe ser un número entero.")
    if n_solicitado < 0:
        raise ValueError("n_solicitado no puede ser negativo.")
    if isinstance(periodo_max, bool) or not isinstance(periodo_max, Integral):
        raise TypeError("periodo_max debe ser un número entero.")
    if periodo_max < 0:
        raise ValueError("periodo_max no puede ser negativo.")

    n_real = len(numeros)
    ratio_periodo = None if periodo_max == 0 else n_real / periodo_max

    advertencias: list[str] = []
    if n_real < n_solicitado:
        advertencias.append(
            f"Se generaron {n_real} números de {n_solicitado} solicitados."
        )
    if periodo_max > 0 and n_real > periodo_max * 0.9:
        advertencias.append(
            "Muestra muy cercana al período máximo (más del 90%)."
        )
    if periodo_max > 0 and n_real > periodo_max:
        advertencias.append("La muestra supera el período máximo del generador.")

    if not advertencias:
        calidad = "ALTA"
    elif len(advertencias) == 1:
        calidad = "MEDIA"
    else:
        calidad = "BAJA"

    return {
        "n_solicitado": n_solicitado,
        "n_generado": n_real,
        "periodo_max": periodo_max,
        "ratio_periodo": ratio_periodo,
        "advertencias": advertencias,
        "calidad": calidad,
    }
