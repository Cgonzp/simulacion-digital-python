"""
Tab de Exportación.

Ofrece 3 descargas CSV (J3=B):
  1. Números generados.
  2. Resultados de pruebas (una fila por prueba).
  3. Eventos del partido (una fila por evento).

Cada descarga con su preview (2-3 filas) para que el usuario sepa qué baja.
"""

from __future__ import annotations

import io
from datetime import datetime

import pandas as pd
import streamlit as st

from src.ui.state import AppState


def render_tab_export(state: AppState) -> None:
    """Renderiza el tab de exportación."""
    if not state.hay_reporte:
        st.info("📊 Genera números primero (sidebar) para poder exportar.")
        return

    reporte = state.get_reporte()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    st.subheader("💾 Exportar resultados")
    st.caption("Descarga los resultados en formato CSV para análisis externo.")

    # 1. Números
    _render_export_numeros(reporte, timestamp)

    st.markdown("---")

    # 2. Resultados de pruebas
    _render_export_pruebas(reporte, timestamp)

    st.markdown("---")

    # 3. Eventos del partido (si hay)
    _render_export_eventos(state, timestamp)


# --------------------------------------------------------------------------- #
# 1. Números generados
# --------------------------------------------------------------------------- #

def _render_export_numeros(reporte, timestamp: str) -> None:
    st.markdown("### 🔢 Números generados")
    df = pd.DataFrame({
        "indice": range(len(reporte.numeros)),
        "numero": reporte.numeros,
    })

    col1, col2 = st.columns([3, 1])
    with col1:
        st.caption(f"Total: {len(df):,} números")
        st.dataframe(df.head(3), use_container_width=True, hide_index=True)
    with col2:
        st.download_button(
            "📥 Descargar CSV",
            data=_df_a_csv(df),
            file_name=f"numeros_{timestamp}.csv",
            mime="text/csv",
            use_container_width=True,
            key="dl_numeros",
        )


# --------------------------------------------------------------------------- #
# 2. Resultados de pruebas
# --------------------------------------------------------------------------- #

def _render_export_pruebas(reporte, timestamp: str) -> None:
    st.markdown("### 🧪 Resultados de pruebas")

    if not reporte.resultados:
        st.info("No hay resultados de pruebas para exportar.")
        return

    filas = []
    for r in reporte.resultados.values():
        filas.append({
            "prueba": r.nombre,
            "resultado": r.resultado,
            "estadistico": r.estadistico,
            "valor_p": r.valor_p,
            "alpha": r.alpha,
            "valor_critico": r.valor_critico,
            "grados_libertad": r.grados_libertad,
            "n": r.n,
            "advertencias": "; ".join(r.advertencias) if r.advertencias else "",
        })
    df = pd.DataFrame(filas)

    col1, col2 = st.columns([3, 1])
    with col1:
        st.caption(f"Total: {len(df)} pruebas")
        st.dataframe(
            df[["prueba", "resultado", "estadistico", "valor_p"]],
            use_container_width=True,
            hide_index=True,
        )
    with col2:
        st.download_button(
            "📥 Descargar CSV",
            data=_df_a_csv(df),
            file_name=f"pruebas_{timestamp}.csv",
            mime="text/csv",
            use_container_width=True,
            key="dl_pruebas",
        )


# --------------------------------------------------------------------------- #
# 3. Eventos del partido
# --------------------------------------------------------------------------- #

def _render_export_eventos(state: AppState, timestamp: str) -> None:
    st.markdown("### ⚽ Eventos del partido")

    if not state.hay_partido:
        st.info(
            "No hay partido simulado. Ve al Tab ⚽ Fútbol y simula uno primero."
        )
        return

    reporte_partido = state.get_partido()
    filas = []
    for e in reporte_partido.eventos:
        filas.append({
            "minuto": e.minuto,
            "equipo": e.equipo,
            "tipo": e.tipo,
            "descripcion": e.descripcion,
            "marcador": e.marcador,
            "goles_local": e.goles_local,
            "goles_visitante": e.goles_visitante,
        })
    df = pd.DataFrame(filas)

    col1, col2 = st.columns([3, 1])
    with col1:
        st.caption(f"Total: {len(df)} eventos")
        st.dataframe(
            df[["minuto", "equipo", "tipo", "marcador"]].head(3),
            use_container_width=True,
            hide_index=True,
        )
    with col2:
        st.download_button(
            "📥 Descargar CSV",
            data=_df_a_csv(df),
            file_name=f"eventos_{timestamp}.csv",
            mime="text/csv",
            use_container_width=True,
            key="dl_eventos",
        )


# --------------------------------------------------------------------------- #
# Helper
# --------------------------------------------------------------------------- #

def _df_a_csv(df: pd.DataFrame) -> str:
    """Convierte un DataFrame a CSV string (UTF-8, line endings \\n)."""
    buffer = io.StringIO()
    df.to_csv(buffer, index=False, encoding="utf-8", lineterminator="\n")
    return buffer.getvalue()
