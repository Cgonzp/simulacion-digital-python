"""Generador Fibonacci retrasado con operaciones modulares."""

from __future__ import annotations

from typing import Any

from .base import GeneradorBase, validar_entero


class GeneradorFibonacciRetrasado(GeneradorBase[tuple[int, ...]]):
    """
    Generador Fibonacci retrasado: X_n = (X_{n-1} OP X_{n-k}) mod m.

    Operaciones soportadas: ``suma``, ``resta``, ``multiplicacion``.
    """

    OPERACIONES = ("suma", "resta", "multiplicacion")

    def __init__(
        self,
        semillas: list[int],
        m: int,
        operacion: str = "suma",
    ) -> None:
        validar_entero("m", m, minimo=2)

        if not isinstance(semillas, (list, tuple)):
            raise TypeError("Las semillas deben proporcionarse en una lista o tupla.")
        if len(semillas) < 2:
            raise ValueError("Se requieren al menos 2 semillas (k >= 2).")
        for i, s in enumerate(semillas):
            validar_entero(f"semillas[{i}]", s)

        if not isinstance(operacion, str):
            raise TypeError("La operación debe ser una cadena de texto.")
        if operacion not in self.OPERACIONES:
            raise ValueError(
                f"Operación inválida. Opciones: {', '.join(self.OPERACIONES)}."
            )

        self.semillas_originales = list(semillas)
        self.semillas = [s % m for s in semillas]
        self.k = len(semillas)
        self.m = m
        self.operacion = operacion

    # ------------------------- contrato base ------------------------- #

    def _estado_inicial(self) -> tuple[int, ...]:
        return tuple(self.semillas)

    def _calcular_nuevo_valor(self, anterior: int, retrasado: int) -> int:
        if self.operacion == "suma":
            return (anterior + retrasado) % self.m
        if self.operacion == "resta":
            return (anterior - retrasado) % self.m
        return (anterior * retrasado) % self.m

    def _siguiente_estado(self, estado: tuple[int, ...]) -> tuple[int, ...]:
        nuevo = self._calcular_nuevo_valor(estado[-1], estado[0])
        return estado[1:] + (nuevo,)

    def _normalizar(self, estado: tuple[int, ...]) -> float:
        return estado[-1] / self.m

    def _info_extra(self) -> dict[str, Any]:
        return {
            "retardo": self.k,
            "operacion": self.operacion,
            "semillas_originales": self.semillas_originales,
            "semillas_normalizadas": self.semillas,
            "modulo": self.m,
        }

    def _validar_parametros(self) -> list[str]:
        adv: list[str] = []
        if self.k < 2:
            adv.append("k < 2: no es un generador Fibonacci real.")
        if self.operacion == "multiplicacion" and any(s == 0 for s in self.semillas):
            adv.append(
                "Operación multiplicación con semilla 0: la secuencia colapsará a 0."
            )
        return adv
