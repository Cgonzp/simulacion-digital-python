"""
Helpers de UI reutilizables.

Funciones que combinan Streamlit + lógica para reducir duplicación en
los tabs.
"""

from __future__ import annotations

import streamlit as st

from src.estadistica.base import ResultadoPrueba

# --------------------------------------------------------------------------- #
# Advertencias
# --------------------------------------------------------------------------- #

def mostrar_advertencias(advertencias: list[str]) -> None:
    """
    Muestra una lista de advertencias en Streamlit.

    Si la lista está vacía, no hace nada.

    Args:
        advertencias: lista de mensajes.
    """
    if not advertencias:
        return
    with st.expander(f"⚠️ Advertencias ({len(advertencias)})", expanded=False):
        for adv in advertencias:
            st.warning(adv)


# --------------------------------------------------------------------------- #
# Formato de resultados
# --------------------------------------------------------------------------- #

def formatear_resultado(resultado: ResultadoPrueba) -> str:
    """
    Devuelve un string con el resultado y p-valor formateado.

    Ejemplo:
        >>> formatear_resultado(r)  # r.resultado="PASA", r.valor_p=0.82
        'PASA (p = 0.8200)'
    """
    return f"{resultado.resultado} (p = {resultado.valor_p:.4f})"


def mostrar_resultado_prueba(resultado: ResultadoPrueba) -> None:
    """
    Muestra un ``ResultadoPrueba`` en Streamlit con formato compacto.

    Renderiza:
      - Título con nombre y PASA/FALLA (verde/rojo).
      - Métricas: estadístico, p-valor, valor crítico, grados de libertad.
      - Detalles expandibles (si los hay).
      - Advertencias (si las hay).

    Args:
        resultado: ``ResultadoPrueba`` a mostrar.
    """
    color = "green" if resultado.pasa else "red"
    icono = "✅" if resultado.pasa else "❌"

    st.markdown(
        f"### {icono} {resultado.nombre} — "
        f"<span style='color:{color}'>{resultado.resultado}</span>",
        unsafe_allow_html=True,
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Estadístico", f"{resultado.estadistico:.4f}")
    with col2:
        st.metric("p-valor", f"{resultado.valor_p:.4f}")
    with col3:
        if resultado.valor_critico is not None:
            st.metric("Valor crítico", f"{resultado.valor_critico:.4f}")
        else:
            st.metric("Valor crítico", "—")
    with col4:
        if resultado.grados_libertad is not None:
            st.metric("Grados libertad", resultado.grados_libertad)
        else:
            st.metric("Grados libertad", "—")

    if resultado.detalles:
        with st.expander("📋 Detalles"):
            st.json(_serializar_detalles(resultado.detalles))

    if resultado.advertencias:
        for adv in resultado.advertencias:
            st.warning(adv)


def _serializar_detalles(detalles: dict) -> dict:
    """Convierte valores no serializables a tipos JSON-compatibles."""
    resultado: dict = {}
    for k, v in detalles.items():
        if isinstance(v, (int, float, str, bool)) or v is None:
            resultado[k] = v
        elif isinstance(v, (list, tuple)):
            resultado[k] = [_serializar_detalles({"x": x})["x"] for x in v]
        elif isinstance(v, dict):
            resultado[k] = _serializar_detalles(v)
        else:
            resultado[k] = str(v)
    return resultado
