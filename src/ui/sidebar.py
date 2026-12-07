"""
Sidebar de configuración del generador.

Solo configura el **generador**. La configuración de pruebas y fútbol
vive en sus respectivos tabs.
"""

from __future__ import annotations

from dataclasses import dataclass

import streamlit as st

from src.generadores import (
    GeneradorBase,
    GeneradorCompuestoMultiplicativo,
    GeneradorCongruencialAditivo,
    GeneradorCongruencialMixto,
    GeneradorCongruencialMultiplicativo,
    GeneradorFibonacciRetrasado,
)

# Nombres legibles → claves internas
METODOS = {
    "Mixto": "mixto",
    "Multiplicativo": "multiplicativo",
    "Aditivo": "aditivo",
    "Fibonacci Retrasado": "fibonacci",
    "Compuesto": "compuesto",
}


@dataclass
class ConfiguracionSidebar:
    """Resultado de la configuración del sidebar."""

    generador: GeneradorBase | None
    n: int
    boton_generar: bool


def render_sidebar() -> ConfiguracionSidebar:
    """
    Renderiza el sidebar y devuelve la configuración del generador.

    Returns:
        ``ConfiguracionSidebar`` con el generador construido (o ``None``
        si aún no se ha pulsado "Generar"), ``n`` y si se pulsó el botón.
    """
    st.sidebar.header("⚙️ Configuración del generador")

    metodo_nombre = st.sidebar.selectbox(
        "Método de generación:",
        list(METODOS.keys()),
        key="metodo_generador",
    )
    metodo = METODOS[metodo_nombre]

    n = st.sidebar.number_input(
        "Cantidad de números:",
        min_value=100,
        max_value=1_000_000,
        value=1000,
        step=100,
        key="n_numeros",
    )

    generador = _construir_generador(metodo)

    st.sidebar.markdown("---")
    boton = st.sidebar.button(
        "🎲 Generar números",
        type="primary",
        use_container_width=True,
        disabled=(generador is None),
    )

    if generador is None:
        st.sidebar.info(
            "Completa los parámetros del generador para habilitar el botón."
        )

    return ConfiguracionSidebar(
        generador=generador,
        n=int(n),
        boton_generar=boton,
    )


def _construir_generador(metodo: str) -> GeneradorBase | None:
    """
    Construye el generador según el método seleccionado.

    Devuelve ``None`` si los parámetros están incompletos o son inválidos.
    """
    st.sidebar.subheader("Parámetros")

    if metodo == "mixto":
        return _sidebar_mixto()
    if metodo == "multiplicativo":
        return _sidebar_multiplicativo()
    if metodo == "aditivo":
        return _sidebar_aditivo()
    if metodo == "fibonacci":
        return _sidebar_fibonacci()
    if metodo == "compuesto":
        return _sidebar_compuesto()
    return None


def _sidebar_mixto() -> GeneradorBase | None:
    col1, col2 = st.sidebar.columns(2)
    with col1:
        a = st.number_input("a", value=1664525, key="a_mixto")
        semilla = st.number_input("Semilla", value=12345, key="s_mixto")
    with col2:
        c = st.number_input("c", value=1013904223, key="c_mixto")
        m = st.number_input("m", value=2**32, key="m_mixto", step=1)
    try:
        return GeneradorCongruencialMixto(
            semilla=int(semilla), a=int(a), c=int(c), m=int(m)
        )
    except (ValueError, TypeError) as exc:
        st.sidebar.error(f"❌ {exc}")
        return None


def _sidebar_multiplicativo() -> GeneradorBase | None:
    col1, col2 = st.sidebar.columns(2)
    with col1:
        a = st.number_input("a", value=1664525, key="a_mult")
        semilla = st.number_input("Semilla", value=12345, key="s_mult")
    with col2:
        m = st.number_input("m", value=2**32, key="m_mult", step=1)
    try:
        return GeneradorCongruencialMultiplicativo(
            semilla=int(semilla), a=int(a), m=int(m)
        )
    except (ValueError, TypeError) as exc:
        st.sidebar.error(f"❌ {exc}")
        return None


def _sidebar_aditivo() -> GeneradorBase | None:
    k = st.sidebar.number_input(
        "Retardo (k):", min_value=2, max_value=100, value=5, key="k_adit"
    )
    m = st.sidebar.number_input("m", value=2**32, key="m_adit", step=1)
    semilla_base = st.sidebar.number_input(
        "Semilla base:", value=12345, key="s_adit"
    )

    if st.sidebar.button("Regenerar semillas", key="regen_semillas_adit"):
        st.session_state["_seed_adit_actual"] = semilla_base

    if "_seed_adit_actual" not in st.session_state:
        st.session_state["_seed_adit_actual"] = semilla_base

    semillas = _generar_semillas(
        int(st.session_state["_seed_adit_actual"]), int(k)
    )

    st.sidebar.caption(f"Semillas generadas (k={k}): {semillas[:5]}...")

    try:
        return GeneradorCongruencialAditivo(semillas=semillas, m=int(m))
    except (ValueError, TypeError) as exc:
        st.sidebar.error(f"❌ {exc}")
        return None


def _sidebar_fibonacci() -> GeneradorBase | None:
    k = st.sidebar.number_input(
        "Retardo (k):", min_value=2, max_value=100, value=5, key="k_fib"
    )
    m = st.sidebar.number_input("m", value=2**32, key="m_fib", step=1)
    operacion = st.sidebar.selectbox(
        "Operación:", ["suma", "resta", "multiplicacion"], key="op_fib"
    )
    semilla_base = st.sidebar.number_input(
        "Semilla base:", value=12345, key="s_fib"
    )

    if "_seed_fib_actual" not in st.session_state:
        st.session_state["_seed_fib_actual"] = semilla_base

    semillas = _generar_semillas(
        int(st.session_state["_seed_fib_actual"]), int(k)
    )

    st.sidebar.caption(f"Semillas generadas (k={k}): {semillas[:5]}...")

    try:
        return GeneradorFibonacciRetrasado(
            semillas=semillas, m=int(m), operacion=operacion
        )
    except (ValueError, TypeError) as exc:
        st.sidebar.error(f"❌ {exc}")
        return None


def _sidebar_compuesto() -> GeneradorBase | None:
    col1, col2 = st.sidebar.columns(2)
    with col1:
        semilla1 = st.number_input("Semilla 1", value=12345, key="s1_comp")
        semilla2 = st.number_input("Semilla 2", value=67890, key="s2_comp")
    with col2:
        m1 = st.number_input("m1", value=2**32, key="m1_comp", step=1)
        m2 = st.number_input("m2", value=2**31 - 1, key="m2_comp", step=1)
    try:
        return GeneradorCompuestoMultiplicativo(
            semilla1=int(semilla1),
            semilla2=int(semilla2),
            m1=int(m1),
            m2=int(m2),
        )
    except (ValueError, TypeError) as exc:
        st.sidebar.error(f"❌ {exc}")
        return None


def _generar_semillas(semilla_base: int, k: int) -> list[int]:
    """Genera ``k`` semillas derivadas determinísticamente de ``semilla_base``."""
    semillas = [semilla_base % (2**31 - 1)]
    for i in range(1, k):
        semillas.append((semillas[i - 1] * 16807 + 12345) % (2**31 - 1))
    return semillas
