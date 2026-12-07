"""Paquete de pruebas estadísticas y validaciones."""

from .base import ResultadoPrueba, construir_resultado
from .chi_cuadrado import chi_cuadrado_bondad
from .frecuencia import prueba_frecuencia
from .kolmogorov_smirnov import prueba_kolmogorov_smirnov
from .poker import prueba_poker
from .promedios import prueba_promedios
from .resumen import ResumenPruebas
from .series import prueba_series
from .validaciones import (
    validar_alpha,
    validar_entero_positivo,
    validar_muestra,
    validar_n_minimo,
    verificar_calidad_muestra,
)

__all__ = [
    "ResultadoPrueba",
    "construir_resultado",
    "chi_cuadrado_bondad",
    "ResumenPruebas",
    "prueba_promedios",
    "prueba_frecuencia",
    "prueba_series",
    "prueba_kolmogorov_smirnov",
    "prueba_poker",
    "validar_muestra",
    "validar_alpha",
    "validar_entero_positivo",
    "validar_n_minimo",
    "verificar_calidad_muestra",
]
