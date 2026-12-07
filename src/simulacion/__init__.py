"""Capa de orquestación de la simulación."""

from .base import (
    NOMBRES_PRUEBAS,
    ConfiguracionPruebas,
    ReporteCompleto,
)
from .ejecutor import (
    construir_resumen,
    correr_pruebas,
    ejecutar_simulacion,
    generar_y_validar,
)
from .futbol import (
    ConfiguracionPartido,
    EventoPartido,
    ReportePartido,
    simular_partido,
)

__all__ = [
    "NOMBRES_PRUEBAS",
    "ConfiguracionPruebas",
    "ReporteCompleto",
    "generar_y_validar",
    "correr_pruebas",
    "construir_resumen",
    "ejecutar_simulacion",
    "ConfiguracionPartido",
    "EventoPartido",
    "ReportePartido",
    "simular_partido",
]
