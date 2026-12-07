"""
Contratos, validaciones y utilidades comunes a todos los generadores.

Ninguna dependencia de Streamlit, numpy ni pandas. Todo testeable de forma
pura.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Hashable
from dataclasses import dataclass, field
from numbers import Integral
from typing import Any, Generic, TypeVar

# --------------------------------------------------------------------------- #
# Validación
# --------------------------------------------------------------------------- #

def validar_entero(nombre: str, valor: int, minimo: int | None = None) -> None:
    """
    Valida que ``valor`` sea un entero (acepta ``numpy.integer``, ``bool`` no).

    Args:
        nombre: nombre del parámetro para el mensaje de error.
        valor: valor a validar.
        minimo: cota inferior inclusiva opcional.

    Raises:
        TypeError: si no es ``numbers.Integral`` o es ``bool``.
        ValueError: si ``valor < minimo``.
    """
    if isinstance(valor, bool) or not isinstance(valor, Integral):
        raise TypeError(f"{nombre} debe ser un número entero (recibido {type(valor).__name__}).")
    if minimo is not None and valor < minimo:
        raise ValueError(f"{nombre} debe ser mayor o igual a {minimo} (recibido {valor}).")


# --------------------------------------------------------------------------- #
# InfoGeneracion
# --------------------------------------------------------------------------- #

@dataclass
class InfoGeneracion:
    """
    Metadatos devueltos por ``generar()``.

    Los campos comunes van tipados; ``extra`` guarda lo específico de cada
    generador (semillas normalizadas, condición de Hull-Dobell, etc.).
    """
    n_solicitado: int
    n_generado: int
    periodo: int | None = None
    periodo_exacto: bool = False
    metodo_periodo: str | None = None
    advertencias: list[str] = field(default_factory=list)
    extra: dict[str, Any] = field(default_factory=dict)

    def agregar_advertencia(self, mensaje: str) -> None:
        """Añade una advertencia evitando duplicados."""
        if mensaje not in self.advertencias:
            self.advertencias.append(mensaje)


# --------------------------------------------------------------------------- #
# Detección de ciclos (compartido por todos los generadores)
# --------------------------------------------------------------------------- #

EstadoT = TypeVar("EstadoT", bound=Hashable)


def detectar_ciclo(
    estado_inicial: EstadoT,
    siguiente_estado: Callable[[EstadoT], EstadoT],
    max_estados: int = 1_000_000,
) -> dict[str, Any]:
    """
    Detecta el período y preperíodo de una órbita determinista finita.

    Usa un ``dict`` para recordar en qué índice apareció cada estado. Cuando
    se repite uno, el período es ``len(visitados) - indice_primera_aparicion``.

    Complejidad: O(período + preperíodo) en tiempo y memoria. Si se alcanza
    ``max_estados`` sin repetir, devuelve ``periodo=None, exacto=False``.

    Returns:
        dict con claves:
          - ``periodo``: int | None
          - ``preperiodo``: int | None
          - ``exacto``: bool
          - ``metodo``: str
    """
    validar_entero("max_estados", max_estados, minimo=1)

    visitados: dict[EstadoT, int] = {}
    estado = estado_inicial

    while estado not in visitados:
        if len(visitados) >= max_estados:
            return {
                "periodo": None,
                "preperiodo": None,
                "exacto": False,
                "metodo": "Límite de estados alcanzado",
            }
        visitados[estado] = len(visitados)
        estado = siguiente_estado(estado)

    inicio_ciclo = visitados[estado]
    return {
        "periodo": len(visitados) - inicio_ciclo,
        "preperiodo": inicio_ciclo,
        "exacto": True,
        "metodo": "Detección de estados repetidos",
    }


# --------------------------------------------------------------------------- #
# GeneradorBase
# --------------------------------------------------------------------------- #

class GeneradorBase(ABC, Generic[EstadoT]):
    """
    Contrato común de todos los generadores.

    Cada subclase debe implementar:
      - ``_estado_inicial() -> EstadoT``
      - ``_siguiente_estado(estado) -> EstadoT``
      - ``_normalizar(estado) -> float`` (número en [0, 1))
      - ``_info_extra() -> dict`` (parámetros específicos para ``InfoGeneracion.extra``)
      - ``_validar_parametros() -> list[str]`` (advertencias de configuración)
    """

    @abstractmethod
    def _estado_inicial(self) -> EstadoT: ...

    @abstractmethod
    def _siguiente_estado(self, estado: EstadoT) -> EstadoT: ...

    @abstractmethod
    def _normalizar(self, estado: EstadoT) -> float: ...

    @abstractmethod
    def _info_extra(self) -> dict[str, Any]: ...

    def _validar_parametros(self) -> list[str]:
        """Advertencias de configuración. Subclases pueden sobrescribir."""
        return []

    def generar(self, n: int) -> tuple[list[float], InfoGeneracion]:
        """
        Genera exactamente ``n`` números pseudoaleatorios en ``[0, 1)``.

        Raises:
            TypeError: si ``n`` no es entero.
            ValueError: si ``n < 0``.
        """
        validar_entero("n", n, minimo=0)

        estado = self._estado_inicial()
        numeros: list[float] = []

        for _ in range(n):
            estado = self._siguiente_estado(estado)
            numeros.append(self._normalizar(estado))

        info = InfoGeneracion(
            n_solicitado=n,
            n_generado=len(numeros),
            extra=self._info_extra(),
        )
        for adv in self._validar_parametros():
            info.agregar_advertencia(adv)

        return numeros, info

    def analizar_periodo(self, max_estados: int = 1_000_000) -> dict[str, Any]:
        """
        Calcula período y preperíodo de la órbita del estado interno.

        Sobrescribe si tu generador puede reportar el período por teoría
        (ej. Hull-Dobell) sin simular.
        """
        return detectar_ciclo(self._estado_inicial(), self._siguiente_estado, max_estados)

    def __repr__(self) -> str:  # pragma: no cover
        extra = ", ".join(f"{k}={v!r}" for k, v in self._info_extra().items())
        return f"{type(self).__name__}({extra})"
