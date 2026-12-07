"""Capa de interfaz de usuario (Streamlit)."""

from .state import AppState
from .utils import (
    formatear_resultado,
    mostrar_advertencias,
    mostrar_resultado_prueba,
)

__all__ = [
    "AppState",
    "formatear_resultado",
    "mostrar_advertencias",
    "mostrar_resultado_prueba",
]
