"""
Visualización de la simulación de un partido de fútbol.

Funciones públicas:
  - ``graficar_evolucion_partido``: líneas del marcador local/visitante
    a lo largo de los minutos, con marcas verticales en cada gol.
  - ``graficar_eventos_partido``: timeline horizontal con marcadores por
    evento (gol, remate fallado, y opcionalmente posesión).

Ambas aceptan ``ReportePartido`` y devuelven ``Figure``. No dependen de
Streamlit.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from src.simulacion.futbol import ReportePartido

# --------------------------------------------------------------------------- #
# Colores canónicos del proyecto (F4=B)
# --------------------------------------------------------------------------- #

COLOR_LOCAL = "#1f77b4"      # azul
COLOR_VISITANTE = "#d62728"  # rojo
COLOR_GOL = "#2ca02c"        # verde
COLOR_REMATE = "#ff7f0e"     # naranja
COLOR_POSESION = "#7f7f7f"   # gris

MARCADOR_GOL = "●"        # U+25CF, soportado por DejaVu Sans
MARCADOR_REMATE = "○"     # U+25CB, soportado por DejaVu Sans
MARCADOR_POSESION = "·"   # U+00B7, soportado por DejaVu Sans


# --------------------------------------------------------------------------- #
# Validaciones
# --------------------------------------------------------------------------- #

def _validar_reporte(reporte: ReportePartido) -> None:
    """Valida que el reporte tenga los campos mínimos para graficar."""
    if not isinstance(reporte, ReportePartido):
        raise TypeError(
            f"Se esperaba ReportePartido; recibido {type(reporte).__name__}."
        )
    if not reporte.eventos:
        raise ValueError("El reporte no contiene eventos para graficar.")


# --------------------------------------------------------------------------- #
# Evolución del marcador
# --------------------------------------------------------------------------- #

def graficar_evolucion_partido(reporte: ReportePartido) -> Figure:
    """
    Grafica la evolución del marcador local vs. visitante minuto a minuto.

    - Dos líneas (local azul, visitante rojo).
    - Empieza en ``(0, 0)`` (F3.2 = A).
    - Marcas verticales con el minuto de cada gol.
    - Eje X: minutos del partido simulado.

    Args:
        reporte: ``ReportePartido`` con eventos y configuración.

    Returns:
        ``matplotlib.figure.Figure``.

    Raises:
        TypeError: si ``reporte`` no es ``ReportePartido``.
        ValueError: si no hay eventos.
    """
    _validar_reporte(reporte)

    config = reporte.configuracion
    minutos_simulados = reporte.estadisticas["minutos_simulados"]

    # Construir series de goles acumulados por minuto
    minutos = list(range(0, minutos_simulados + 1))
    goles_local_evol = [0] * (minutos_simulados + 1)
    goles_visitante_evol = [0] * (minutos_simulados + 1)

    goles_local = 0
    goles_visitante = 0
    for evento in reporte.eventos:
        if evento.tipo == "gol":
            if evento.equipo == "local":
                goles_local += 1
            else:
                goles_visitante += 1
        # Los arrays están 1-indexados: índice = minuto
        goles_local_evol[evento.minuto] = goles_local
        goles_visitante_evol[evento.minuto] = goles_visitante

    # Rellenar minutos sin eventos (arrastrar el último valor)
    ultimo_local = 0
    ultimo_visitante = 0
    for i in range(len(minutos)):
        if i > 0 and goles_local_evol[i] == 0 and ultimo_local > 0:
            goles_local_evol[i] = ultimo_local
        else:
            ultimo_local = goles_local_evol[i]

        if i > 0 and goles_visitante_evol[i] == 0 and ultimo_visitante > 0:
            goles_visitante_evol[i] = ultimo_visitante
        else:
            ultimo_visitante = goles_visitante_evol[i]

    figura, eje = plt.subplots(figsize=(11, 5))

    eje.plot(
        minutos,
        goles_local_evol,
        label=config.nombre_local,
        color=COLOR_LOCAL,
        linewidth=2.2,
        marker="o",
        markersize=4,
    )
    eje.plot(
        minutos,
        goles_visitante_evol,
        label=config.nombre_visitante,
        color=COLOR_VISITANTE,
        linewidth=2.2,
        marker="o",
        markersize=4,
    )

    # Marcas verticales en cada gol con etiqueta
    for evento in reporte.eventos:
        if evento.tipo == "gol":
            color = COLOR_LOCAL if evento.equipo == "local" else COLOR_VISITANTE
            eje.axvline(
                x=evento.minuto,
                color=COLOR_GOL,
                linestyle="--",
                alpha=0.4,
                linewidth=1,
            )
            eje.annotate(
                f"{MARCADOR_GOL} {evento.minuto}'",
                xy=(evento.minuto, max(goles_local_evol + goles_visitante_evol) * 0.95),
                ha="center",
                fontsize=8,
                color=color,
                rotation=90,
                alpha=0.8,
            )

    eje.set_xlabel("Minuto")
    eje.set_ylabel("Goles acumulados")
    eje.set_title(
        f"Evolución del marcador — {reporte.marcador} ({reporte.resultado_final})"
    )
    eje.set_xlim(0, max(minutos_simulados, 1))
    eje.set_ylim(0, max(max(goles_local_evol), max(goles_visitante_evol)) + 1)
    eje.set_xticks(range(0, max(minutos_simulados, 1) + 1, max(1, minutos_simulados // 6)))
    eje.legend(loc="upper left")
    eje.grid(alpha=0.25)

    figura.tight_layout()
    return figura


# --------------------------------------------------------------------------- #
# Timeline de eventos
# --------------------------------------------------------------------------- #

def graficar_eventos_partido(
    reporte: ReportePartido,
    *,
    incluir_posesiones: bool = False,
) -> Figure:
    """
    Grafica un timeline horizontal con los eventos del partido.

    Filas:
      - Y=1: local
      - Y=0: visitante

    Marcadores:
      - ● (gol): verde
      - ○ (remate fallado): naranja
      - · (posesión): gris, solo si ``incluir_posesiones=True``

    Args:
        reporte: ``ReportePartido`` con eventos.
        incluir_posesiones: si es ``True``, dibuja también las posesiones
            sin remate. Por defecto ``False`` (timeline limpio).

    Returns:
        ``matplotlib.figure.Figure``.

    Raises:
        TypeError: si ``reporte`` no es ``ReportePartido``.
        ValueError: si no hay eventos.
    """
    _validar_reporte(reporte)

    config = reporte.configuracion
    minutos_simulados = reporte.estadisticas["minutos_simulados"]

    figura, eje = plt.subplots(figsize=(12, 3.5))

    # Filas base
    eje.axhline(y=1, color=COLOR_LOCAL, alpha=0.2, linewidth=1)
    eje.axhline(y=0, color=COLOR_VISITANTE, alpha=0.2, linewidth=1)

    # Etiquetas de fila
    eje.text(
        -1, 1, config.nombre_local, ha="right", va="center",
        fontweight="bold", color=COLOR_LOCAL, fontsize=10,
    )
    eje.text(
        -1, 0, config.nombre_visitante, ha="right", va="center",
        fontweight="bold", color=COLOR_VISITANTE, fontsize=10,
    )

    # Dibujar eventos
    for evento in reporte.eventos:
        y = 1 if evento.equipo == "local" else 0
        if evento.tipo == "gol":
            color, marcador = COLOR_GOL, MARCADOR_GOL
        elif evento.tipo == "remate_fallado":
            color, marcador = COLOR_REMATE, MARCADOR_REMATE
        elif evento.tipo == "posesion":
            if not incluir_posesiones:
                continue
            color, marcador = COLOR_POSESION, MARCADOR_POSESION
        else:
            continue

        eje.scatter(
            evento.minuto, y,
            s=120 if evento.tipo == "gol" else 80,
            color=color,
            zorder=3,
            edgecolors="black",
            linewidths=0.5,
        )
        eje.text(
            evento.minuto, y + (0.18 if y == 1 else -0.18),
            marcador,
            ha="center",
            va="center",
            fontsize=10 if evento.tipo == "gol" else 8,
        )

    eje.set_xlim(-3, max(minutos_simulados, 1) + 1)
    eje.set_ylim(-0.6, 1.6)
    eje.set_yticks([0, 1])
    eje.set_yticklabels([])
    eje.set_xlabel("Minuto")
    eje.set_title(f"Timeline de eventos — {reporte.marcador} ({reporte.resultado_final})")
    eje.grid(axis="x", alpha=0.2)
    eje.set_axisbelow(True)

    # Leyenda manual
    from matplotlib.lines import Line2D
    leyenda = [
        Line2D([0], [0], marker="o", color="w", label="Gol",
               markerfacecolor=COLOR_GOL, markersize=10),
        Line2D([0], [0], marker="o", color="w", label="Remate fallado",
               markerfacecolor=COLOR_REMATE, markersize=9),
    ]
    if incluir_posesiones:
        leyenda.append(
            Line2D([0], [0], marker="o", color="w", label="Posesión",
                   markerfacecolor=COLOR_POSESION, markersize=8)
        )
    eje.legend(handles=leyenda, loc="upper right", fontsize=9)

    figura.tight_layout()
    return figura
