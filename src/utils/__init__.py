"""Utilidades matemáticas puras (sin dependencias de Streamlit/numpy)."""

from .matematicas import (
    MAX_ITER_ORDEN,
    calcular_orden,
    cumple_hull_dobell,
    es_potencia_de_dos,
    es_primo,
    es_raiz_primitiva,
    euler_phi,
    factores_primos_distintos,
    factores_unicos,
    factorizar,
    gcd,
    mcm,
    simular_periodo_mixto,
    son_coprimos,
)

__all__ = [
    "MAX_ITER_ORDEN",
    "calcular_orden",
    "cumple_hull_dobell",
    "es_potencia_de_dos",
    "es_primo",
    "es_raiz_primitiva",
    "euler_phi",
    "factores_primos_distintos",
    "factores_unicos",
    "factorizar",
    "gcd",
    "mcm",
    "simular_periodo_mixto",
    "son_coprimos",
]
