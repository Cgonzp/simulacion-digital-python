"""Generador congruencial lineal mixto: X_{n+1} = (a·X_n + c) mod m."""

from __future__ import annotations

from math import gcd
from typing import Any

from src.utils.matematicas import factores_primos_distintos

from .base import GeneradorBase, validar_entero


class GeneradorCongruencialMixto(GeneradorBase[int]):
    """Generador congruencial lineal mixto."""

    def __init__(self, semilla: int, a: int, c: int, m: int) -> None:
        validar_entero("semilla", semilla)
        validar_entero("a", a)
        validar_entero("c", c)
        validar_entero("m", m, minimo=2)

        self.semilla_original = semilla
        self.semilla = semilla % m
        self.a = a
        self.c = c
        self.m = m

        # Cache: Hull-Dobell puede ser O(√m). Se calcula una sola vez.
        self._hull_dobell = self._calcular_hull_dobell()

    # ------------------------- contrato base ------------------------- #

    def _estado_inicial(self) -> int:
        return self.semilla

    def _siguiente_estado(self, estado: int) -> int:
        return (self.a * estado + self.c) % self.m

    def _normalizar(self, estado: int) -> float:
        return estado / self.m

    def _info_extra(self) -> dict[str, Any]:
        return {
            "semilla_original": self.semilla_original,
            "semilla_normalizada": self.semilla,
            "multiplicador": self.a,
            "incremento": self.c,
            "modulo": self.m,
            "hull_dobell": self._hull_dobell,
        }

    def _validar_parametros(self) -> list[str]:
        adv: list[str] = []
        if gcd(self.a, self.m) != 1:
            adv.append("gcd(a, m) != 1: el generador puede degenerar rápidamente.")
        if self.a == 0:
            adv.append("a = 0: la secuencia es constante (todos = c/m).")
        if self.c == 0:
            adv.append("c = 0: es un generador multiplicativo, no mixto.")
        return adv

    # ------------------------- Hull-Dobell --------------------------- #

    def _calcular_hull_dobell(self) -> dict[str, Any]:
        factores = factores_primos_distintos(self.m) if self.m >= 2 else set()
        condiciones = {
            "incremento_y_modulo_coprimos": gcd(self.c, self.m) == 1,
            "factores_primos_dividen_a_menos_uno": all(
                (self.a - 1) % p == 0 for p in factores
            ),
            "condicion_modulo_cuatro": (self.m % 4 != 0 or (self.a - 1) % 4 == 0),
        }
        return {
            "condiciones": condiciones,
            "periodo_maximo_garantizado": all(condiciones.values()),
            "periodo_maximo": self.m if all(condiciones.values()) else None,
        }

    def verificar_hull_dobell(self) -> dict[str, Any]:
        """Devuelve el resultado cacheado del test de Hull-Dobell."""
        return self._hull_dobell

    # ------------------- período (sobrescribe) ----------------------- #

    def analizar_periodo(self, max_estados: int = 1_000_000) -> dict[str, Any]:
        if self._hull_dobell["periodo_maximo_garantizado"]:
            return {
                "periodo": self.m,
                "preperiodo": 0,
                "exacto": True,
                "metodo": "Hull-Dobell (garantizado)",
            }
        return super().analizar_periodo(max_estados)
