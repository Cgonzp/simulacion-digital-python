"""
Punto de entrada de la aplicación Streamlit.

Arquitectura:
  - app.py solo orquesta: set_page_config + sidebar + tabs.
  - La lógica vive en ``src/``.
  - Los tabs se rellenarán en mensajes posteriores.

Para ejecutar::

    streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

from src.simulacion import ejecutar_simulacion
from src.ui import AppState, mostrar_advertencias
from src.ui.sidebar import render_sidebar
from src.ui.tabs import (
    render_tab_export,
    render_tab_futbol,
    render_tab_generacion,
    render_tab_pruebas,
)


def main() -> None:
    st.set_page_config(
        page_title="Simulación Digital",
        page_icon="🎲",
        layout="wide",
    )

    st.title("🎲 Simulación Digital")
    st.caption(
        "Generadores pseudoaleatorios · Pruebas estadísticas · Simulación de fútbol"
    )

    # Estado
    state = AppState(st.session_state)

    # Sidebar (configuración del generador)
    sidebar_config = render_sidebar()

    # Botón "Generar"
    if sidebar_config.boton_generar and sidebar_config.generador is not None:
        with st.spinner("Generando números y ejecutando pruebas..."):
            try:
                reporte = ejecutar_simulacion(
                    generador=sidebar_config.generador,
                    n=sidebar_config.n,
                    config=state.get_config_pruebas(),
                )
                state.set_reporte(reporte)
                # Limpiar partido previo (los números cambiaron)
                state.limpiar_partido()
                st.success(
                    f"✅ {reporte.info_generacion.n_generado} números generados "
                    f"y {reporte.resumen.total} pruebas ejecutadas."
                )
            except Exception as exc:  # noqa: BLE001
                st.error(f"❌ Error al generar: {exc}")

    # Advertencias globales
    if state.hay_reporte:
        reporte = state.get_reporte()
        if reporte.advertencias:
            mostrar_advertencias(reporte.advertencias)

    # Tabs (contenido se rellena en mensajes posteriores)
    tab_gen, tab_pruebas, tab_futbol, tab_export = st.tabs(
        ["📊 Generación", "🧪 Pruebas", "⚽ Fútbol", "💾 Export"]
    )

    with tab_gen:
        render_tab_generacion(state)

        with tab_pruebas:
            render_tab_pruebas(state)

        with tab_futbol:
            render_tab_futbol(state)

        with tab_export:
            render_tab_export(state)


def _mostrar_bienvenida() -> None:
    """Pantalla de bienvenida cuando no hay datos."""
    st.markdown(
        """
        ## 👋 Bienvenido

        Este simulador te permite:

        - **Generar** números pseudoaleatorios con 5 métodos distintos.
        - **Validar** su calidad mediante 5 pruebas estadísticas.
        - **Simular** partidos de fútbol usando esos números.
        - **Exportar** los resultados en CSV.

        ### 🚀 Cómo empezar

        1. Configura el **método y parámetros** del generador en el sidebar.
        2. Pulsa **🎲 Generar números**.
        3. Navega por las pestañas para ver resultados, pruebas y simulación de fútbol.
        """
    )


if __name__ == "__main__":
    main()
