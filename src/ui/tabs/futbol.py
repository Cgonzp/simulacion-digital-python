"""
Tab de Simulación de Fútbol.

Estructura:
  1. Formulario en expander (equipos, probabilidades, minutos).
  2. Botón "Simular partido" (J4=B).
  3. Resultado a ancho completo:
     - Marcador + resultado final.
     - Métricas (goles, remates, posesiones, efectividad).
     - Gráficos: evolución del marcador + timeline de eventos.
     - Tabla resumen de eventos (opcional).
"""

from __future__ import annotations

import streamlit as st

from src.simulacion.futbol import (
    ConfiguracionPartido,
    ReportePartido,
    simular_partido,
)
from src.ui.state import AppState
from src.visualizacion import (
    graficar_eventos_partido,
    graficar_evolucion_partido,
)


def render_tab_futbol(state: AppState) -> None:
    """Renderiza el tab de fútbol."""
    if not state.hay_reporte:
        st.info("📊 Genera números primero (sidebar) para simular un partido.")
        return

    reporte_completo = state.get_reporte()
    numeros = reporte_completo.numeros

    tiene_partido = state.hay_partido

    with st.expander(
        "⚙️ Configuración del partido",
        expanded=not tiene_partido,
    ):
        config = _render_formulario(state)
        boton = st.button(
            "🎮 Simular partido",
            type="primary",
            use_container_width=True,
        )

    if boton:
        _simular(state, numeros, config)

    # Resultado
    if state.hay_partido:
        _render_resultado(state.get_partido())
    elif not boton:
        st.info(
            "Configura los equipos y pulsa **🎮 Simular partido** para ver el resultado."
        )


# --------------------------------------------------------------------------- #
# Formulario
# --------------------------------------------------------------------------- #

def _render_formulario(state: AppState) -> ConfiguracionPartido:
    """Renderiza el formulario y devuelve la configuración."""
    config_actual = state.get_config_partido()

    st.markdown("**Equipos**")
    col1, col2 = st.columns(2)
    with col1:
        nombre_local = st.text_input(
            "Equipo local:",
            value=config_actual.nombre_local,
            key="futbol_local",
        )
    with col2:
        nombre_visitante = st.text_input(
            "Equipo visitante:",
            value=config_actual.nombre_visitante,
            key="futbol_visitante",
        )

    st.markdown("**Probabilidades (%)**")
    col1, col2 = st.columns(2)
    with col1:
        st.caption(f"🟦 {nombre_local}")
        prob_remate_local = st.slider(
            "Prob. remate local:",
            min_value=0, max_value=100,
            value=int(config_actual.prob_remate_local),
            key="futbol_remate_local",
        )
        prob_gol_local = st.slider(
            "Prob. gol local (dado remate):",
            min_value=0, max_value=100,
            value=int(config_actual.prob_gol_local),
            key="futbol_gol_local",
        )
    with col2:
        st.caption(f"🟥 {nombre_visitante}")
        prob_remate_visitante = st.slider(
            "Prob. remate visitante:",
            min_value=0, max_value=100,
            value=int(config_actual.prob_remate_visitante),
            key="futbol_remate_visitante",
        )
        prob_gol_visitante = st.slider(
            "Prob. gol visitante (dado remate):",
            min_value=0, max_value=100,
            value=int(config_actual.prob_gol_visitante),
            key="futbol_gol_visitante",
        )

    total_minutos = st.slider(
        "Duración del partido (minutos):",
        min_value=10, max_value=120,
        value=int(config_actual.total_minutos),
        step=5,
        key="futbol_minutos",
    )

    return ConfiguracionPartido(
        nombre_local=nombre_local.strip() or "Equipo Local",
        nombre_visitante=nombre_visitante.strip() or "Equipo Visitante",
        prob_remate_local=float(prob_remate_local),
        prob_gol_local=float(prob_gol_local),
        prob_remate_visitante=float(prob_remate_visitante),
        prob_gol_visitante=float(prob_gol_visitante),
        total_minutos=int(total_minutos),
    )


# --------------------------------------------------------------------------- #
# Simulación
# --------------------------------------------------------------------------- #

def _simular(state: AppState, numeros, config: ConfiguracionPartido) -> None:
    """Ejecuta la simulación y actualiza el estado."""
    with st.spinner("Simulando partido..."):
        try:
            reporte = simular_partido(numeros, config)
            state.set_partido(reporte)
            state.set_config_partido(config)
            st.success(f"✅ Partido simulado: {reporte.marcador}")
        except Exception as exc:  # noqa: BLE001
            st.error(f"❌ Error al simular: {exc}")


# --------------------------------------------------------------------------- #
# Resultado
# --------------------------------------------------------------------------- #

def _render_resultado(reporte: ReportePartido) -> None:
    """Renderiza el resultado del partido."""
    config = reporte.configuracion

    st.markdown("---")
    st.subheader("🏆 Resultado")

    col1, col2, col3 = st.columns([1, 2, 1])
    with col1:
        st.markdown(f"### 🟦 {config.nombre_local}")
    with col2:
        st.markdown(
            f"<h1 style='text-align: center; margin: 0;'>"
            f"{reporte.marcador}</h1>",
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(f"### 🟥 {config.nombre_visitante}")

    st.markdown(
        f"<p style='text-align: center; font-size: 1.2em;'>"
        f"<b>{reporte.resultado_final}</b></p>",
        unsafe_allow_html=True,
    )

    if reporte.advertencias:
        with st.expander(f"⚠️ Advertencias ({len(reporte.advertencias)})"):
            for adv in reporte.advertencias:
                st.warning(adv)

    _render_metricas(reporte)
    _render_graficos(reporte)
    _render_eventos_goles(reporte)


def _render_metricas(reporte: ReportePartido) -> None:
    """Muestra métricas en 4 columnas."""
    stats = reporte.estadisticas
    config = reporte.configuracion

    st.markdown("#### 📊 Estadísticas")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(f"⚽ Goles {config.nombre_local}", stats["goles_local"])
    with col2:
        st.metric(f"⚽ Goles {config.nombre_visitante}", stats["goles_visitante"])
    with col3:
        st.metric("🎯 Remates", f"{stats['remates_local']} - {stats['remates_visitante']}")
    with col4:
        st.metric("💼 Posesiones", f"{stats['posesiones_local']} - {stats['posesiones_visitante']}")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(
            f"Efectividad {config.nombre_local}",
            f"{stats['efectividad_local']:.1f}%",
        )
    with col2:
        st.metric(
            f"Efectividad {config.nombre_visitante}",
            f"{stats['efectividad_visitante']:.1f}%",
        )
    with col3:
        st.metric("Minutos con gol", len(stats["minutos_con_gol"]))
    with col4:
        st.metric("Minutos simulados", f"{stats['minutos_simulados']}/{stats['minutos_solicitados']}")


def _render_graficos(reporte: ReportePartido) -> None:
    """Renderiza los 2 gráficos (evolución + timeline)."""
    st.markdown("#### 📈 Gráficos")

    st.markdown("**Evolución del marcador**")
    try:
        fig = graficar_evolucion_partido(reporte)
        st.pyplot(fig)
    except Exception as exc:  # noqa: BLE001
        st.error(f"No se pudo generar la evolución: {exc}")

    st.markdown("**Timeline de eventos**")
    try:
        fig = graficar_eventos_partido(reporte, incluir_posesiones=False)
        st.pyplot(fig)
    except Exception as exc:  # noqa: BLE001
        st.error(f"No se pudo generar el timeline: {exc}")


def _render_eventos_goles(reporte: ReportePartido) -> None:
    """Muestra los goles en una tabla cronológica."""
    goles = [e for e in reporte.eventos if e.tipo == "gol"]
    if not goles:
        st.info("Sin goles en el partido.")
        return

    st.markdown("#### ⚽ Goles")
    import pandas as pd

    filas = []
    for e in goles:
        equipo = (
            reporte.configuracion.nombre_local
            if e.equipo == "local"
            else reporte.configuracion.nombre_visitante
        )
        filas.append({
            "Minuto": e.minuto,
            "Equipo": equipo,
            "Marcador": e.marcador,
        })
    st.dataframe(pd.DataFrame(filas), use_container_width=True, hide_index=True)
