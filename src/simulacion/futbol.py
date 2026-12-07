"""
Simulación de un partido de fútbol a partir de números pseudoaleatorios.

Función pura: recibe ``numeros`` (en [0, 1)) y una ``ConfiguracionPartido``;
devuelve un ``ReportePartido`` con eventos, marcador y estadísticas. No
depende de Streamlit ni de matplotlib.

Regla del consumo de números (igual al monolito original):
  - Cada minuto consume 2 números: uno para remate, otro para gol.
  - La posesión alterna: local → visitante → local → ...
  - ``num_remate * 100 <= prob_remate`` → hay remate.
  - Si hay remate y ``num_gol * 100 <= prob_gol`` → gol.
  - Si hay remate pero no gol → remate fallado.
  - Si no hay remate → posesión sin remate.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.estadistica.validaciones import validar_muestra

# --------------------------------------------------------------------------- #
# Configuración
# --------------------------------------------------------------------------- #

@dataclass
class ConfiguracionPartido:
    """
    Parámetros de la simulación de un partido.

    Attributes:
        nombre_local: nombre del equipo local.
        nombre_visitante: nombre del equipo visitante.
        prob_remate_local: % de probabilidad de remate del local (0-100).
        prob_gol_local: % de probabilidad de gol del local dado remate (0-100).
        prob_remate_visitante: % de probabilidad de remate del visitante.
        prob_gol_visitante: % de probabilidad de gol del visitante dado remate.
        total_minutos: duración del partido en minutos (>= 1).
    """

    nombre_local: str = "Equipo Local"
    nombre_visitante: str = "Equipo Visitante"
    prob_remate_local: float = 30.0
    prob_gol_local: float = 40.0
    prob_remate_visitante: float = 25.0
    prob_gol_visitante: float = 35.0
    total_minutos: int = 90

    def __post_init__(self) -> None:
        self._validar_probabilidad("prob_remate_local", self.prob_remate_local)
        self._validar_probabilidad("prob_gol_local", self.prob_gol_local)
        self._validar_probabilidad("prob_remate_visitante", self.prob_remate_visitante)
        self._validar_probabilidad("prob_gol_visitante", self.prob_gol_visitante)

        if not isinstance(self.total_minutos, int) or isinstance(self.total_minutos, bool):
            raise TypeError("total_minutos debe ser un entero.")
        if self.total_minutos < 1:
            raise ValueError("total_minutos debe ser al menos 1.")

        if not isinstance(self.nombre_local, str) or not self.nombre_local.strip():
            raise ValueError("nombre_local debe ser una cadena no vacía.")
        if not isinstance(self.nombre_visitante, str) or not self.nombre_visitante.strip():
            raise ValueError("nombre_visitante debe ser una cadena no vacía.")

    @staticmethod
    def _validar_probabilidad(nombre: str, valor: float) -> None:
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            raise TypeError(f"{nombre} debe ser un número.")
        if not (0.0 <= float(valor) <= 100.0):
            raise ValueError(f"{nombre} debe estar entre 0 y 100.")


# --------------------------------------------------------------------------- #
# Eventos y reporte
# --------------------------------------------------------------------------- #

@dataclass
class EventoPartido:
    """
    Evento de un minuto del partido.

    Attributes:
        minuto: minuto del partido (1-indexado).
        equipo: ``"local"`` o ``"visitante"``.
        tipo: ``"gol"``, ``"remate_fallado"`` o ``"posesion"``.
        descripcion: texto legible del evento.
        num_remate: valor del número de remate * 100 (0-100).
        num_gol: valor del número de gol * 100 (0-100).
        marcador: marcador al final del minuto ("L-V").
        goles_local: goles del local tras este minuto.
        goles_visitante: goles del visitante tras este minuto.
    """

    minuto: int
    equipo: str
    tipo: str
    descripcion: str
    num_remate: float
    num_gol: float
    marcador: str
    goles_local: int
    goles_visitante: int


@dataclass
class ReportePartido:
    """
    Resultado completo de una simulación de partido.

    Attributes:
        configuracion: configuración usada.
        resultado_final: ``"Victoria del <equipo>"`` o ``"Empate"``.
        marcador: marcador final ("L-V").
        eventos: lista de ``EventoPartido`` minuto a minuto.
        numeros_utilizados: números consumidos (len = 2 * minutos simulados).
        estadisticas: dict con goles, remates, posesiones, efectividades,
            minutos_con_gol, minutos_simulados, minutos_solicitados.
        advertencias: advertencias no bloqueantes (ej. números impares).
    """

    configuracion: ConfiguracionPartido
    resultado_final: str
    marcador: str
    eventos: list[EventoPartido] = field(default_factory=list)
    numeros_utilizados: list[float] = field(default_factory=list)
    estadisticas: dict[str, Any] = field(default_factory=dict)
    advertencias: list[str] = field(default_factory=list)

    def agregar_advertencia(self, mensaje: str) -> None:
        if mensaje not in self.advertencias:
            self.advertencias.append(mensaje)


# --------------------------------------------------------------------------- #
# Simulación
# --------------------------------------------------------------------------- #

def simular_partido(
    numeros,
    config: ConfiguracionPartido | None = None,
) -> ReportePartido:
    """
    Simula un partido de fútbol consumiendo 2 números por minuto.

    Args:
        numeros: secuencia de números en ``[0, 1)`` (lista o ``np.ndarray``).
        config: configuración del partido. Por defecto,
            ``ConfiguracionPartido()``.

    Returns:
        ``ReportePartido`` con el marcador, eventos y estadísticas.

    Raises:
        TypeError: si ``numeros`` no es numérico.
        ValueError: si ``numeros`` está vacío, fuera de rango, o contiene
            ``NaN``/``inf``.

    Notes:
        Si ``len(numeros)`` es impar, se ignora el último y se añade
        advertencia. Si hay menos de ``2 * total_minutos`` números, se
        simulan ``len(numeros) // 2`` minutos y se añade advertencia.
    """
    if config is None:
        config = ConfiguracionPartido()

    muestra = validar_muestra(numeros)  # valida rango, finitud, ndim

    n_pares_disponibles = len(muestra) // 2

    advertencias: list[str] = []

    # Advertencia si impar
    if len(muestra) % 2 != 0:
        advertencias.append(
            f"Se recibieron {len(muestra)} números (impar); "
            "se ignora el último al no formar par."
        )

    # Advertencia si no alcanza para los minutos solicitados
    minutos_simulados = min(n_pares_disponibles, config.total_minutos)
    if n_pares_disponibles < config.total_minutos:
        advertencias.append(
            f"Números insuficientes: se simulan {minutos_simulados} minutos "
            f"de {config.total_minutos} solicitados."
        )

    # Contadores
    goles_local = 0
    goles_visitante = 0
    remates_local = 0
    remates_visitante = 0
    posesiones_local = 0
    posesiones_visitante = 0
    minutos_con_gol: list[int] = []

    eventos: list[EventoPartido] = []
    numeros_utilizados: list[float] = []

    for minuto in range(1, minutos_simulados + 1):
        idx = (minuto - 1) * 2
        num_remate = float(muestra[idx])
        num_gol = float(muestra[idx + 1])
        numeros_utilizados.extend([num_remate, num_gol])

        # Posesión alterna: minuto 1 → local, minuto 2 → visitante, ...
        es_local = (minuto % 2 == 1)
        equipo = "local" if es_local else "visitante"

        if es_local:
            posesiones_local += 1
            prob_remate = config.prob_remate_local
            prob_gol = config.prob_gol_local
            nombre = config.nombre_local
        else:
            posesiones_visitante += 1
            prob_remate = config.prob_remate_visitante
            prob_gol = config.prob_gol_visitante
            nombre = config.nombre_visitante

        porc_remate = num_remate * 100
        porc_gol = num_gol * 100

        if porc_remate <= prob_remate:
            # Hay remate
            if es_local:
                remates_local += 1
            else:
                remates_visitante += 1

            if porc_gol <= prob_gol:
                # GOL
                if es_local:
                    goles_local += 1
                else:
                    goles_visitante += 1
                minutos_con_gol.append(minuto)
                eventos.append(EventoPartido(
                    minuto=minuto,
                    equipo=equipo,
                    tipo="gol",
                    descripcion=f"⚽ ¡GOOL de {nombre}!",
                    num_remate=porc_remate,
                    num_gol=porc_gol,
                    marcador=f"{goles_local}-{goles_visitante}",
                    goles_local=goles_local,
                    goles_visitante=goles_visitante,
                ))
            else:
                # Remate fallado
                eventos.append(EventoPartido(
                    minuto=minuto,
                    equipo=equipo,
                    tipo="remate_fallado",
                    descripcion=f"🎯 Remate de {nombre} atajado",
                    num_remate=porc_remate,
                    num_gol=porc_gol,
                    marcador=f"{goles_local}-{goles_visitante}",
                    goles_local=goles_local,
                    goles_visitante=goles_visitante,
                ))
        else:
            # Posesión sin remate
            eventos.append(EventoPartido(
                minuto=minuto,
                equipo=equipo,
                tipo="posesion",
                descripcion=f"⚡ Posesión de {nombre} sin remate",
                num_remate=porc_remate,
                num_gol=porc_gol,
                marcador=f"{goles_local}-{goles_visitante}",
                goles_local=goles_local,
                goles_visitante=goles_visitante,
            ))

    # Resultado
    if goles_local > goles_visitante:
        resultado_final = f"Victoria de {config.nombre_local}"
    elif goles_visitante > goles_local:
        resultado_final = f"Victoria de {config.nombre_visitante}"
    else:
        resultado_final = "Empate"

    # Efectividades
    efectividad_local = (
        (goles_local / remates_local * 100) if remates_local > 0 else 0.0
    )
    efectividad_visitante = (
        (goles_visitante / remates_visitante * 100) if remates_visitante > 0 else 0.0
    )

    estadisticas = {
        "goles_local": goles_local,
        "goles_visitante": goles_visitante,
        "remates_local": remates_local,
        "remates_visitante": remates_visitante,
        "posesiones_local": posesiones_local,
        "posesiones_visitante": posesiones_visitante,
        "efectividad_local": efectividad_local,
        "efectividad_visitante": efectividad_visitante,
        "minutos_con_gol": minutos_con_gol,
        "minutos_simulados": minutos_simulados,
        "minutos_solicitados": config.total_minutos,
    }

    reporte = ReportePartido(
        configuracion=config,
        resultado_final=resultado_final,
        marcador=f"{goles_local}-{goles_visitante}",
        eventos=eventos,
        numeros_utilizados=numeros_utilizados,
        estadisticas=estadisticas,
    )
    for adv in advertencias:
        reporte.agregar_advertencia(adv)
    return reporte
