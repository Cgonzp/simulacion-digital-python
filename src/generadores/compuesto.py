"""
Generador compuesto multiplicativo.

Combina dos generadores multiplicativos con salida z = (x + y) mod q.
Reporta período del par (x, y) **y** de la salida z.
"""

from __future__ import annotations

from math import gcd
from typing import Any

from .base import GeneradorBase, detectar_ciclo, validar_entero


class GeneradorCompuestoMultiplicativo(GeneradorBase[tuple[int, int]]):
    """Combina dos generadores congruenciales multiplicativos."""

    def __init__(
        self,
        semilla1: int,
        semilla2: int,
        m1: int,
        m2: int,
        a1: int = 1664525,
        a2: int = 22695477,
    ) -> None:
        validar_entero("semilla1", semilla1)
        validar_entero("semilla2", semilla2)
        validar_entero("m1", m1, minimo=2)
        validar_entero("m2", m2, minimo=2)
        validar_entero("a1", a1)
        validar_entero("a2", a2)

        self.semilla1_original = semilla1
        self.semilla2_original = semilla2
        self.semilla1 = semilla1 % m1
        self.semilla2 = semilla2 % m2

        self.m1, self.m2 = m1, m2
        self.a1, self.a2 = a1, a2
        self.modulo_combinacion = min(m1, m2)

    # ------------------------- contrato base ------------------------- #

    def _estado_inicial(self) -> tuple[int, int]:
        return (self.semilla1, self.semilla2)

    def _siguiente_estado(self, estado: tuple[int, int]) -> tuple[int, int]:
        x, y = estado
        return (self.a1 * x) % self.m1, (self.a2 * y) % self.m2

    def _normalizar(self, estado: tuple[int, int]) -> float:
        x, y = estado
        z = (x + y) % self.modulo_combinacion
        return z / self.modulo_combinacion

    def _info_extra(self) -> dict[str, Any]:
        return {
            "semilla1_original": self.semilla1_original,
            "semilla2_original": self.semilla2_original,
            "semilla1_normalizada": self.semilla1,
            "semilla2_normalizada": self.semilla2,
            "multiplicador1": self.a1,
            "multiplicador2": self.a2,
            "modulo1": self.m1,
            "modulo2": self.m2,
            "modulo_combinacion": self.modulo_combinacion,
        }

    def _validar_parametros(self) -> list[str]:
        adv: list[str] = []
        if gcd(self.a1, self.m1) != 1:
            adv.append("gcd(a1, m1) != 1: el subgenerador 1 puede colapsar.")
        if gcd(self.a2, self.m2) != 1:
            adv.append("gcd(a2, m2) != 1: el subgenerador 2 puede colapsar.")
        if self.semilla1 == 0:
            adv.append("semilla1 ≡ 0 (mod m1): subgenerador 1 constante en 0.")
        if self.semilla2 == 0:
            adv.append("semilla2 ≡ 0 (mod m2): subgenerador 2 constante en 0.")
        return adv

    # ------------------- período: par Y salida (decisión C) ---------- #

    def analizar_periodo(self, max_estados: int = 1_000_000) -> dict[str, Any]:
        """
        Reporta período del par (x, y) y de la salida z por separado.

        El período de la salida puede ser MENOR que el del par: dos estados
        distintos del par pueden producir el mismo z.
        """
        periodo_par = detectar_ciclo(
            self._estado_inicial(), self._siguiente_estado, max_estados
        )
        periodo_salida = detectar_ciclo(
            self._estado_inicial(),
            lambda e: self._siguiente_estado(e),
            max_estados,
        )
        # Para la salida usamos z como clave (no el estado completo):
        def _siguiente_y_z(estado: tuple[int, int]) -> tuple[int, int]:
            return self._siguiente_estado(estado)

        # Recalculamos con clave = z
        z_visitados: dict[float, int] = {}
        estado = self._estado_inicial()
        i = 0
        while self._normalizar(estado) not in z_visitados:
            if i >= max_estados:
                periodo_salida = {
                    "periodo": None,
                    "preperiodo": None,
                    "exacto": False,
                    "metodo": "Límite de estados alcanzado (salida)",
                }
                break
            z_visitados[self._normalizar(estado)] = i
            estado = self._siguiente_estado(estado)
            i += 1
        else:
            inicio = z_visitados[self._normalizar(estado)]
            periodo_salida = {
                "periodo": len(z_visitados) - inicio,
                "preperiodo": inicio,
                "exacto": True,
                "metodo": "Detección de colisiones en la salida",
            }

        return {
            "periodo": periodo_par["periodo"],
            "preperiodo": periodo_par["preperiodo"],
            "exacto": periodo_par["exacto"] and periodo_salida["exacto"],
            "metodo": "Par + salida",
            "periodo_par": periodo_par,
            "periodo_salida": periodo_salida,
        }
