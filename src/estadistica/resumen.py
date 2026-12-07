"""
Resumen agregado de varias pruebas estadísticas.

Lógica de presentación separada de la lógica estadística, para que
``app.py`` sea una capa delgada y esta parte sea testeable.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .base import ResultadoPrueba


@dataclass
class ResumenPruebas:
    """Agregado de resultados de varias pruebas."""

    resultados: list[ResultadoPrueba] = field(default_factory=list)

    # ------------------------- propiedades ------------------------- #

    @property
    def total(self) -> int:
        return len(self.resultados)

    @property
    def pasan(self) -> int:
        return sum(1 for r in self.resultados if r.pasa)

    @property
    def fallan(self) -> int:
        return self.total - self.pasan

    @property
    def tasa_exito(self) -> float:
        """Proporción de pruebas que pasan (0.0 a 1.0). 0 si no hay pruebas."""
        return self.pasan / self.total if self.total else 0.0

    @property
    def todas_pasan(self) -> bool:
        return self.total > 0 and self.fallan == 0

    # ------------------------- helpers ------------------------- #

    def agregar(self, resultado: ResultadoPrueba) -> None:
        """Añade un resultado al resumen."""
        self.resultados.append(resultado)

    def agregar_muchos(self, resultados: list[ResultadoPrueba]) -> None:
        """Añade varios resultados."""
        self.resultados.extend(resultados)

    def nombres_fallidos(self) -> list[str]:
        """Lista los nombres de las pruebas que fallaron."""
        return [r.nombre for r in self.resultados if not r.pasa]

    def como_dict(self) -> dict:
        """Versión serializable (para logs/JSON)."""
        return {
            "total": self.total,
            "pasan": self.pasan,
            "fallan": self.fallan,
            "tasa_exito": self.tasa_exito,
            "todas_pasan": self.todas_pasan,
            "pruebas_fallidas": self.nombres_fallidos(),
        }
