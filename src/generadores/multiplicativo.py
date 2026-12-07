"""Generador congruencial multiplicativo: X_{n+1} = (a·X_n) mod m."""

from __future__ import annotations

from math import gcd
from typing import Any

from src.utils.matematicas import (
    calcular_orden,
    es_potencia_de_dos,
    es_primo,
)

from .base import GeneradorBase, validar_entero


class GeneradorCongruencialMultiplicativo(GeneradorBase[int]):
    """Generador congruencial multiplicativo."""

    def __init__(self, semilla: int, a: int, m: int) -> None:
        validar_entero("semilla", semilla)
        validar_entero("a", a)
        validar_entero("m", m, minimo=2)

        self.semilla_original = semilla
        self.semilla = semilla % m
        self.a = a
        self.m = m

        self._condiciones = self._calcular_condiciones()

    # ------------------------- contrato base ------------------------- #

    def _estado_inicial(self) -> int:
        return self.semilla

    def _siguiente_estado(self, estado: int) -> int:
        return (self.a * estado) % self.m

    def _normalizar(self, estado: int) -> float:
        return estado / self.m

    def _info_extra(self) -> dict[str, Any]:
        return {
            "semilla_original": self.semilla_original,
            "semilla_normalizada": self.semilla,
            "multiplicador": self.a,
            "modulo": self.m,
            "condiciones_periodo": self._condiciones,
        }

    def _validar_parametros(self) -> list[str]:
        adv: list[str] = []
        if self.semilla == 0:
            adv.append("Semilla ≡ 0 (mod m): la secuencia es constante en 0.0.")
        if gcd(self.a, self.m) != 1:
            adv.append("gcd(a, m) != 1: la secuencia puede colapsar a 0.")
        if self.a == 0:
            adv.append("a = 0: todos los números generados son 0.0.")
        if self.a == 1:
            adv.append("a = 1: la secuencia es constante (semilla/m).")
        return adv

    # ------------------ condiciones de período ---------------------- #

    def _calcular_condiciones(self) -> dict[str, Any]:
        condiciones: dict[str, bool] = {}
        periodo_maximo_teorico: int | None = None
        garantia = False
        tipo_modulo = "compuesto general"

        if es_potencia_de_dos(self.m):
            tipo_modulo = "potencia de 2"
            k = self.m.bit_length() - 1
            if k >= 3:
                condiciones["multiplicador_congruente_3_o_5_modulo_8"] = (
                    self.a % 8 in (3, 5)
                )
                condiciones["semilla_impar"] = self.semilla % 2 == 1
                periodo_maximo_teorico = 2 ** (k - 2)
                garantia = all(condiciones.values())
            else:
                condiciones["modulo_suficiente"] = False

        elif es_primo(self.m):
            tipo_modulo = "primo"
            coprimos = gcd(self.a, self.m) == 1
            semilla_valida = self.semilla != 0
            condiciones["multiplicador_coprimo_con_modulo"] = coprimos
            condiciones["semilla_no_nula_modulo"] = semilla_valida

            if coprimos and semilla_valida:
                orden = calcular_orden(self.a, self.m)
                periodo_maximo_teorico = self.m - 1
                condiciones["multiplicador_raiz_primitiva"] = (orden == self.m - 1)
                garantia = condiciones["multiplicador_raiz_primitiva"]

        else:
            # Compuesto general: reportar φ(m) y orden si es viable.
            phi = self._euler_phi(self.m)
            periodo_maximo_teorico = phi
            if gcd(self.a, self.m) == 1 and self.semilla != 0:
                condiciones["multiplicador_coprimo_con_modulo"] = True
                orden = calcular_orden(self.a, self.m)
                condiciones["orden_igual_phi"] = orden == phi

        return {
            "tipo_modulo": tipo_modulo,
            "condiciones": condiciones,
            "periodo_maximo_garantizado": garantia,
            "periodo_maximo_teorico": periodo_maximo_teorico,
            "periodo_maximo": periodo_maximo_teorico if garantia else None,
        }

    @staticmethod
    def _euler_phi(n: int) -> int:
        """φ de Euler (local; evita import extra)."""
        from src.utils.matematicas import euler_phi
        return euler_phi(n)

    def verificar_condiciones_periodo_maximo(self) -> dict[str, Any]:
        """Devuelve las condiciones cacheadas."""
        return self._condiciones

    # ------------------- período (sobrescribe) ----------------------- #

    def analizar_periodo(self, max_estados: int = 1_000_000) -> dict[str, Any]:
        if self._condiciones["periodo_maximo_garantizado"]:
            return {
                "periodo": self._condiciones["periodo_maximo_teorico"],
                "preperiodo": 0,
                "exacto": True,
                "metodo": "Condiciones teóricas (período máximo garantizado)",
            }
        return super().analizar_periodo(max_estados)
