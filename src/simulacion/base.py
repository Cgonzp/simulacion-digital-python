"""
Tipos base para la capa de simulación (orquestación).

Define:
  - ``ConfiguracionPruebas``: parámetros de las pruebas a ejecutar.
  - ``ReporteCompleto``: resultado completo del pipeline generar → validar →
    pruebas → resumen.
  - Constantes de nombres canónicos de pruebas.

Este módulo es **puro**: no depende de Streamlit ni de matplotlib.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.estadistica.base import ResultadoPrueba
from src.estadistica.resumen import ResumenPruebas
from src.generadores.base import InfoGeneracion

# Nombres canónicos de las pruebas. Deben coincidir con las claves que usa
# el ejecutor internamente.
NOMBRES_PRUEBAS = ("promedios", "frecuencia", "series", "kolmogorov_smirnov", "poker")


@dataclass
class ConfiguracionPruebas:
    """
    Parámetros para ejecutar las pruebas estadísticas.

    Attributes:
        pruebas: lista de nombres de pruebas a ejecutar. Por defecto, todas.
            Nombres válidos: ver ``NOMBRES_PRUEBAS``.
        alpha: nivel de significancia (default 0.05).
        k_frecuencia: número de intervalos para ``prueba_frecuencia`` (default 10).
        k_series: número de intervalos por dimensión para ``prueba_series``
            (default 5 → 25 celdas).
        digitos_poker: dígitos por mano para ``prueba_poker`` (3, 4 o 5). Default 5.
        periodo_max: período del generador para el diagnóstico de calidad.
            ``0`` significa desconocido.
    """

    pruebas: list[str] = field(default_factory=lambda: list(NOMBRES_PRUEBAS))
    alpha: float = 0.05
    k_frecuencia: int = 10
    k_series: int = 5
    digitos_poker: int = 5
    periodo_max: int = 0

    def __post_init__(self) -> None:
        # Validación ligera; las validaciones estrictas las hacen las pruebas.
        desconocidas = set(self.pruebas) - set(NOMBRES_PRUEBAS)
        if desconocidas:
            raise ValueError(
                f"Pruebas desconocidas: {sorted(desconocidas)}. "
                f"Válidas: {NOMBRES_PRUEBAS}."
            )


@dataclass
class ReporteCompleto:
    """
    Resultado completo de un pipeline ``ejecutar_simulacion``.

    Attributes:
        numeros: muestra generada.
        info_generacion: metadatos del generador (período, advertencias, etc.).
        calidad: dict devuelto por ``verificar_calidad_muestra``.
        resultados: nombre de prueba → ``ResultadoPrueba``. Solo contiene
            las pruebas que se ejecutaron con éxito.
        pruebas_omitidas: nombre de prueba → razón por la que se omitió
            (ej. "requiere n>=126"). No contiene las pruebas ejecutadas.
        resumen: agregado de los resultados obtenidos.
        advertencias: advertencias consolidadas del pipeline (generador +
            calidad + pruebas).
        configuracion: configuración usada en esta ejecución.
    """

    numeros: list[float]
    info_generacion: InfoGeneracion
    calidad: dict[str, Any]
    resultados: dict[str, ResultadoPrueba] = field(default_factory=dict)
    pruebas_omitidas: dict[str, str] = field(default_factory=dict)
    resumen: ResumenPruebas = field(default_factory=ResumenPruebas)
    advertencias: list[str] = field(default_factory=list)
    configuracion: ConfiguracionPruebas = field(default_factory=ConfiguracionPruebas)

    # ------------------------- helpers ------------------------- #

    def agregar_advertencia(self, mensaje: str) -> None:
        """Añade una advertencia evitando duplicados."""
        if mensaje not in self.advertencias:
            self.advertencias.append(mensaje)

    @property
    def pruebas_ejecutadas(self) -> list[str]:
        """Nombres de las pruebas que sí se ejecutaron (orden de configuración)."""
        return [p for p in self.configuracion.pruebas if p in self.resultados]

    @property
    def hubo_omisiones(self) -> bool:
        return bool(self.pruebas_omitidas)

    def __repr__(self) -> str:  # pragma: no cover
        return (
            f"ReporteCompleto(n={len(self.numeros)}, "
            f"pruebas_ejecutadas={len(self.resultados)}, "
            f"omitidas={len(self.pruebas_omitidas)}, "
            f"resumen={self.resumen.como_dict()})"
        )
