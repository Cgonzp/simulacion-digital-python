"""
Tab de Pruebas Estadísticas.

Secciones:
  1. Configuración local (alpha, k_frecuencia, k_series, digitos_poker).
  2. Botón "Re-correr pruebas" con feedback de cambios.
  3. Resumen rápido (tabla compacta D-lite).
  4. Gráfico de resumen (barras con p-valores).
  5. Pruebas omitidas (si las hay, con razones).
  6. Detalle expandible por prueba.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.simulacion import (
    ConfiguracionPruebas,
    construir_resumen,
    correr_pruebas,
)
from src.ui.state import AppState
from src.ui.utils import mostrar_resultado_prueba
from src.visualizacion import graficar_resumen

# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #

def render_tab_pruebas(state: AppState) -> None:
    """Renderiza el tab de pruebas."""
    if not state.hay_reporte:
        st.info("📊 Genera números primero (sidebar) para ver las pruebas.")
        return

    reporte = state.get_reporte()

    _render_configuracion(state, reporte)
    _render_resumen_rapido(reporte)
    _render_grafico_resumen(reporte)
    _render_pruebas_omitidas(reporte)
    _render_detalle_por_prueba(reporte)


# --------------------------------------------------------------------------- #
# 1. Configuración local
# --------------------------------------------------------------------------- #

def _render_configuracion(state: AppState, reporte) -> None:
    st.subheader("⚙️ Configuración de pruebas")

    config_actual = reporte.configuracion

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        alpha = st.number_input(
            "Alpha (α)",
            min_value=0.001,
            max_value=0.5,
            value=float(config_actual.alpha),
            step=0.01,
            format="%.3f",
            key="pruebas_alpha",
            help="Nivel de significancia. Típico: 0.05, 0.01, 0.10.",
        )
    with col2:
        k_frec = st.number_input(
            "K (frecuencia)",
            min_value=2,
            max_value=50,
            value=int(config_actual.k_frecuencia),
            step=1,
            key="pruebas_k_frec",
            help="Intervalos para la prueba de frecuencia. Frecuencia esperada = n/k ≥ 5.",
        )
    with col3:
        k_series = st.number_input(
            "K (series)",
            min_value=2,
            max_value=20,
            value=int(config_actual.k_series),
            step=1,
            key="pruebas_k_series",
            help="Intervalos por dimensión para series (celdas = k²).",
        )
    with col4:
        digitos = st.selectbox(
            "Dígitos (poker)",
            options=[3, 4, 5],
            index=[3, 4, 5].index(config_actual.digitos_poker),
            key="pruebas_digitos",
            help="Longitud de la mano de póker.",
        )

    config_nueva = ConfiguracionPruebas(
        pruebas=config_actual.pruebas,
        alpha=float(alpha),
        k_frecuencia=int(k_frec),
        k_series=int(k_series),
        digitos_poker=int(digitos),
        periodo_max=config_actual.periodo_max,
    )

    boton = st.button("🔄 Re-correr pruebas", type="primary", use_container_width=True)

    if boton:
        _reejecutar_pruebas(state, reporte, config_nueva)


def _reejecutar_pruebas(state: AppState, reporte, config_nueva) -> None:
    """Re-ejecuta las pruebas con la nueva config y actualiza el estado."""
    omitidas_antes = set(reporte.pruebas_omitidas.keys())

    with st.spinner("Re-ejecutando pruebas..."):
        try:
            nuevos_resultados, nuevas_omitidas = correr_pruebas(
                reporte.numeros, config_nueva
            )
            reporte.resultados = nuevos_resultados
            reporte.pruebas_omitidas = nuevas_omitidas
            reporte.configuracion = config_nueva
            reporte.resumen = construir_resumen(nuevos_resultados, nuevas_omitidas)
            state.set_reporte(reporte)

            # Feedback de cambios en omitidas
            omitidas_despues = set(nuevas_omitidas.keys())
            nuevas_omitidas_reales = omitidas_despues - omitidas_antes
            omitidas_que_corren = omitidas_antes - omitidas_despues

            st.success(
                f"✅ {len(nuevos_resultados)} pruebas ejecutadas, "
                f"{len(nuevas_omitidas)} omitidas."
            )

            if omitidas_que_corren:
                st.info(
                    f"ℹ️ Ahora corren (antes omitidas): "
                    f"{', '.join(sorted(omitidas_que_corren))}"
                )
            if nuevas_omitidas_reales:
                st.warning(
                    f"⚠️ Ahora omitidas (antes corrían): "
                    f"{', '.join(sorted(nuevas_omitidas_reales))}"
                )
        except Exception as exc:  # noqa: BLE001
            st.error(f"❌ Error al re-ejecutar: {exc}")


# --------------------------------------------------------------------------- #
# 2. Resumen rápido (D-lite)
# --------------------------------------------------------------------------- #

def _render_resumen_rapido(reporte) -> None:
    st.subheader("📊 Resumen rápido")

    if not reporte.resultados:
        st.warning("No hay pruebas ejecutadas con éxito.")
        return

    filas = []
    for _nombre, r in reporte.resultados.items():
        filas.append({
            "Prueba": r.nombre,
            "Estado": "✅ PASA" if r.pasa else "❌ FALLA",
            "p-valor": f"{r.valor_p:.4f}",
            "α": f"{r.alpha:.3f}",
        })
    df = pd.DataFrame(filas)

    st.dataframe(df, use_container_width=True, hide_index=True)

    resumen = reporte.resumen
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Pruebas ejecutadas", resumen.total)
    with col2:
        st.metric("Pasan", resumen.pasan)
    with col3:
        st.metric("Fallan", resumen.fallan)
    with col4:
        st.metric("Tasa de éxito", f"{resumen.tasa_exito * 100:.1f}%")


# --------------------------------------------------------------------------- #
# 3. Gráfico de resumen
# --------------------------------------------------------------------------- #

def _render_grafico_resumen(reporte) -> None:
    if not reporte.resultados:
        return

    st.subheader("📈 Gráfico de resultados")
    try:
        fig = graficar_resumen(reporte.resumen)
        st.pyplot(fig)
    except Exception as exc:  # noqa: BLE001
        st.error(f"No se pudo generar el gráfico: {exc}")


# --------------------------------------------------------------------------- #
# 4. Pruebas omitidas
# --------------------------------------------------------------------------- #

def _render_pruebas_omitidas(reporte) -> None:
    if not reporte.pruebas_omitidas:
        return

    st.subheader("⚠️ Pruebas omitidas")
    st.caption(
        "Estas pruebas no se ejecutaron por falta de muestra suficiente "
        "u otra condición. Ajusta la configuración para habilitarlas."
    )
    for _nombre, razon in reporte.pruebas_omitidas.items():
        st.warning(f"**{_nombre}**: {razon}")


# --------------------------------------------------------------------------- #
# 5. Detalle por prueba
# --------------------------------------------------------------------------- #

def _render_detalle_por_prueba(reporte) -> None:
    if not reporte.resultados:
        return

    st.subheader("🔍 Detalle por prueba")

    for _nombre, resultado in reporte.resultados.items():
        icono = "✅" if resultado.pasa else "❌"
        titulo = f"{icono} {resultado.nombre} — {resultado.resultado}"
        with st.expander(titulo, expanded=False):
            mostrar_resultado_prueba(resultado)
