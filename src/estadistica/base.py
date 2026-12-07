"""
Contrato común de las pruebas estadísticas.

``ResultadoPrueba`` es el dataclass que devuelven todas las pruebas. Campos
comunes tipados; ``detalles`` guarda lo específico de cada prueba (intervalos
de confianza, tablas de frecuencias, grupos de poker, etc.).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

ResultadoLiteral = Literal["PASA", "FALLA"]


@dataclass
class ResultadoPrueba:
    """
    Resultado de una prueba estadística.

    Attributes:
        nombre: nombre legible de la prueba (ej. "Prueba de promedios").
        estadistico: valor del estadístico de contraste (Z, D, χ², etc.).
        valor_p: p-valor asociado al estadístico.
        alpha: nivel de significancia usado (típicamente 0.05).
        resultado: ``"PASA"`` si no se rechaza H0; ``"FALLA"`` si se rechaza.
        n: tamaño de la muestra usada (puede ser ``None`` si no aplica).
        grados_libertad: grados de libertad (solo χ²; ``None`` en otras).
        valor_critico: valor crítico del contraste para ``alpha`` (Z, D o χ²).
        advertencias: mensajes no bloqueantes (muestra pequeña, aproximaciones).
        detalles: información adicional específica de cada prueba.
    """

    nombre: str
    estadistico: float
    valor_p: float
    alpha: float
    resultado: ResultadoLiteral
    n: int | None = None
    grados_libertad: int | None = None
    valor_critico: float | None = None
    advertencias: list[str] = field(default_factory=list)
    detalles: dict[str, Any] = field(default_factory=dict)

    # ------------------------- helpers ------------------------- #

    def agregar_advertencia(self, mensaje: str) -> None:
        """Añade una advertencia evitando duplicados."""
        if mensaje not in self.advertencias:
            self.advertencias.append(mensaje)

    @property
    def pasa(self) -> bool:
        """Atajo booleano de ``resultado == 'PASA'``."""
        return self.resultado == "PASA"

    def __repr__(self) -> str:  # pragma: no cover
        return (
            f"ResultadoPrueba(nombre={self.nombre!r}, "
            f"estadistico={self.estadistico:.4f}, "
            f"p={self.valor_p:.4f}, "
            f"alpha={self.alpha}, "
            f"resultado={self.resultado!r})"
        )


def construir_resultado(
    *,
    nombre: str,
    estadistico: float,
    valor_p: float,
    alpha: float,
    valor_critico: float | None = None,
    n: int | None = None,
    grados_libertad: int | None = None,
    advertencias: list[str] | None = None,
    detalles: dict[str, Any] | None = None,
) -> ResultadoPrueba:
    """
    Construye un ``ResultadoPrueba`` calculando ``resultado`` a partir del
    p-valor y ``alpha``.

    Regla de decisión (estándar): se **rechaza H0** (FALLA) si
    ``valor_p < alpha``; en caso contrario **no se rechaza** (PASA).
    """
    resultado: ResultadoLiteral = "PASA" if valor_p >= alpha else "FALLA"
    return ResultadoPrueba(
        nombre=nombre,
        estadistico=float(estadistico),
        valor_p=float(valor_p),
        alpha=float(alpha),
        resultado=resultado,
        n=n,
        grados_libertad=grados_libertad,
        valor_critico=float(valor_critico) if valor_critico is not None else None,
        advertencias=list(advertencias) if advertencias else [],
        detalles=dict(detalles) if detalles else {},
    )
