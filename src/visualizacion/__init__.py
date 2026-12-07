"""Visualización de resultados de simulación."""

from .distribucion import graficar_distribucion
from .frecuencias import graficar_frecuencias
from .futbol import graficar_eventos_partido, graficar_evolucion_partido
from .resumen import graficar_resumen
from .serie_temporal import graficar_serie_temporal

__all__ = [
    "graficar_distribucion",
    "graficar_frecuencias",
    "graficar_resumen",
    "graficar_serie_temporal",
    "graficar_evolucion_partido",
    "graficar_eventos_partido",
]
