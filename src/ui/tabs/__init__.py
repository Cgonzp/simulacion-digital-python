"""Tabs de la aplicación Streamlit."""

from .export import render_tab_export
from .futbol import render_tab_futbol
from .generacion import render_tab_generacion
from .pruebas import render_tab_pruebas

__all__ = [
    "render_tab_generacion",
    "render_tab_pruebas",
    "render_tab_futbol",
    "render_tab_export",
]
