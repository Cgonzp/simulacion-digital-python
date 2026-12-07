"""
Tab de Generación + Calidad.

Muestra:
  - Métricas clave (n, período, eficiencia, calidad).
  - Advertencias de calidad con sugerencias (si aplica).
  - Info del generador (parámetros, condiciones de período).
  - 3 gráficos: distribución, frecuencias, serie temporal.
  - Tabla expandible con los primeros 100 números.
"""

from __future__ import annotations

import streamlit as st

from src.simulacion.base import ReporteCompleto
from src.ui.state import AppState
from src.visualizacion import (
    graficar_distribucion,
    graficar_frecuencias,
    graficar_serie_temporal,
)


def render_tab_generacion(state: AppState) -> None:
    """
    Renderiza el tab de generación + calidad.

    Si no hay ``ReporteCompleto`` en el estado, muestra un mensaje de
    bienvenida. Si lo hay, muestra el análisis completo.
    """
    if not state.hay_reporte:
        _mostrar_bienvenida()
        return

    reporte = state.get_reporte()

    _render_metricas_clave(reporte)
    _render_advertencias_calidad(reporte)
    _render_info_generador(reporte)
    _render_graficos(reporte)
    _render_tabla_numeros(reporte)


# --------------------------------------------------------------------------- #
# Secciones
# --------------------------------------------------------------------------- #

def _mostrar_bienvenida() -> None:
    st.markdown(
        """
        ## 👋 Bienvenido al Tab de Generación

        Este es el primer paso del flujo:

        1. **Configura** un generador en el sidebar (método + parámetros + N).
        2. Pulsa **🎲 Generar números**.
        3. Verás aquí el análisis de calidad, los gráficos y los primeros números.

        Una vez generados los números, podrás:
        - Ejecutar **pruebas estadísticas** en el Tab 🧪.
        - Simular un **partido de fútbol** en el Tab ⚽.
        - **Exportar** los resultados en el Tab 💾.
        """
    )


def _render_metricas_clave(reporte: ReporteCompleto) -> None:
    st.subheader("📈 Resultados de la generación")

    info = reporte.info_generacion
    calidad = reporte.calidad

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Números generados", f"{info.n_generado:,}")
    with col2:
        periodo_str = f"{info.periodo:,}" if info.periodo is not None else "desconocido"
        st.metric("Período", periodo_str)
    with col3:
        eficiencia = (
            (info.n_generado / info.n_solicitado * 100) if info.n_solicitado else 100.0
        )
        st.metric("Eficiencia", f"{eficiencia:.1f}%")
    with col4:
        nivel_calidad = calidad.get("calidad", "—")
        icono_calidad = {"ALTA": "🟢", "MEDIA": "🟡", "BAJA": "🔴"}.get(
            nivel_calidad, "⚪"
        )
        st.metric("Calidad", f"{icono_calidad} {nivel_calidad}")


def _render_advertencias_calidad(reporte: ReporteCompleto) -> None:
    advertencias = reporte.calidad.get("advertencias", [])
    nivel = reporte.calidad.get("calidad", "ALTA")

    if not advertencias:
        st.success("✅ Sin problemas detectados en la muestra.")
        return

    if nivel == "BAJA":
        st.error(f"🔴 **Calidad BAJA** — {len(advertencias)} advertencia(s):")
    elif nivel == "MEDIA":
        st.warning(f"🟡 **Calidad MEDIA** — {len(advertencias)} advertencia(s):")
    else:
        st.info(f"ℹ️ **Calidad {nivel}** — {len(advertencias)} advertencia(s):")

    for adv in advertencias:
        st.markdown(f"- {adv}")

    # Sugerencias accionables si calidad no es ALTA
    if nivel in ("MEDIA", "BAJA"):
        _render_sugerencias(reporte)


def _render_sugerencias(reporte: ReporteCompleto) -> None:
    info = reporte.info_generacion
    periodo = info.periodo
    sugerencias: list[str] = []

    if periodo is not None and info.n_generado > periodo:
        sugerencias.append(
            f"Reduce N a un valor menor que el período del generador "
            f"(actual: {info.n_generado:,} > período: {periodo:,})."
        )
        sugerencias.append(
            "O usa un generador con período mayor "
            "(ej. mixto con m=2³² y Hull-Dobell completo)."
        )
    elif periodo is not None and info.n_generado > periodo * 0.9:
        sugerencias.append(
            f"La muestra está muy cerca del período ({info.n_generado:,} de {periodo:,}). "
            "Reduce N o cambia a un generador con mayor período."
        )

    if sugerencias:
        with st.expander("💡 Sugerencias de acción", expanded=True):
            for s in sugerencias:
                st.markdown(f"- {s}")


def _render_info_generador(reporte: ReporteCompleto) -> None:
    info = reporte.info_generacion

    with st.expander("📋 Información detallada del generador", expanded=False):
        if info.periodo_exacto:
            st.write(
                f"**Período exacto:** {info.periodo:,} "
                f"*(método: {info.metodo_periodo})*"
            )
        elif info.periodo is not None:
            st.write(f"**Período estimado:** {info.periodo:,}")

        st.write(f"**N solicitado:** {info.n_solicitado:,}")
        st.write(f"**N generado:** {info.n_generado:,}")

        if info.advertencias:
            st.write("**Advertencias del generador:**")
            for adv in info.advertencias:
                st.markdown(f"- {adv}")

        if info.extra:
            st.write("**Parámetros y condiciones:**")
            st.json(_serializar_para_json(info.extra))


def _render_graficos(reporte: ReporteCompleto) -> None:
    st.subheader("📊 Análisis visual")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Distribución vs U(0,1)**")
        try:
            fig = graficar_distribucion(reporte.numeros, bins=20)
            st.pyplot(fig)
        except Exception as exc:  # noqa: BLE001
            st.error(f"No se pudo generar el histograma: {exc}")

    with col2:
        st.markdown("**Frecuencias por intervalo**")
        try:
            fig = graficar_frecuencias(reporte.numeros, k=10)
            st.pyplot(fig)
        except Exception as exc:  # noqa: BLE001
            st.error(f"No se pudo generar las frecuencias: {exc}")

    st.markdown("**Serie temporal (primeros 200 números)**")
    try:
        fig = graficar_serie_temporal(reporte.numeros, k=200)
        st.pyplot(fig)
    except Exception as exc:  # noqa: BLE001
        st.error(f"No se pudo generar la serie temporal: {exc}")


def _render_tabla_numeros(reporte: ReporteCompleto) -> None:
    import pandas as pd

    st.subheader("🔢 Primeros números generados")

    max_mostrar = min(100, len(reporte.numeros))
    datos = {
        "Índice": range(max_mostrar),
        "Valor": [f"{x:.8f}" for x in reporte.numeros[:max_mostrar]],
    }
    df = pd.DataFrame(datos)

    with st.expander(f"Ver primeros {max_mostrar} números", expanded=False):
        st.dataframe(df, use_container_width=True, hide_index=True)


# --------------------------------------------------------------------------- #
# Helper
# --------------------------------------------------------------------------- #

def _serializar_para_json(obj) -> dict | list | str:
    """Serializa recursivamente para ``st.json`` (que requiere JSON-compatible)."""
    if isinstance(obj, dict):
        return {k: _serializar_para_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_serializar_para_json(v) for v in obj]
    if isinstance(obj, (int, float, str, bool)) or obj is None:
        return obj
    return str(obj)
