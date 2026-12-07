"""Generador congruencial aditivo (Fibonacci retrasado de suma)."""

from __future__ import annotations

from typing import Any

from .base import GeneradorBase, validar_entero


class GeneradorCongruencialAditivo(GeneradorBase[tuple[int, ...]]):
    """
    Generador aditivo: X_n = (X_{n-1} + X_{n-k}) mod m.

    El estado interno es una ventana deslizante de ``k`` valores.
    """

    def __init__(self, semillas: list[int], m: int) -> None:
        validar_entero("m", m, minimo=2)

        if not isinstance(semillas, (list, tuple)):
            raise TypeError("Las semillas deben proporcionarse en una lista o tupla.")
        if len(semillas) < 2:
            raise ValueError("Se requieren al menos 2 semillas (k >= 2).")
        for i, s in enumerate(semillas):
            validar_entero(f"semillas[{i}]", s)

        self.semillas_originales = list(semillas)
        self.semillas = [s % m for s in semillas]
        self.k = len(semillas)
        self.m = m

    # ------------------------- contrato base ------------------------- #

    def _estado_inicial(self) -> tuple[int, ...]:
        return tuple(self.semillas)

    def _siguiente_estado(self, estado: tuple[int, ...]) -> tuple[int, ...]:
        nuevo = (estado[-1] + estado[0]) % self.m
        return estado[1:] + (nuevo,)

    def _normalizar(self, estado: tuple[int, ...]) -> float:
        return estado[-1] / self.m

    def _info_extra(self) -> dict[str, Any]:
        return {
            "retardo": self.k,
            "semillas_originales": self.semillas_originales,
            "semillas_normalizadas": self.semillas,
            "modulo": self.m,
        }

    def _validar_parametros(self) -> list[str]:
        adv: list[str] = []
        if self.k < 2:
            adv.append("k < 2: no es un generador aditivo real.")
        if all(s == 0 for s in self.semillas):
            adv.append("Todas las semillas son 0: secuencia constante en 0.0.")
        return adv
