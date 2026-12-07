"""
Gestión del estado de la aplicación Streamlit.

Streamlit re-ejecuta el script completo en cada interacción. Para no perder
datos (números generados, reportes, etc.), guardamos todo en
``st.session_state`` a través de la clase ``AppState``.

Ventajas frente a acceder a ``st.session_state["key"]`` directo:
  - Tipado claro de las claves.
  - Métodos auxiliares (``hay_reporte``, ``limpiar``, etc.).
  - Testeable sin Streamlit (los tests inyectan un dict).
"""

from __future__ import annotations

from typing import Any

from src.simulacion.base import ConfiguracionPruebas, ReporteCompleto
from src.simulacion.futbol import ReportePartido

# Claves canónicas en session_state
_KEY_REPORTE = "reporte_completo"
_KEY_PARTIDO = "reporte_partido"
_KEY_CONFIG_PRUEBAS = "configuracion_pruebas"
_KEY_CONFIG_PARTIDO = "configuracion_partido"
_KEY_ULTIMA_GENERACION = "ultima_generacion"


class AppState:
    """
    Wrapper sobre ``st.session_state`` con claves tipadas.

    En producción, se instancia en ``app.py`` pasando ``st.session_state``.
    En tests, se pasa un ``dict`` normal (simula session_state).

    Ejemplo de uso::

        state = AppState(st.session_state)
        state.set_reporte(reporte)
        if state.hay_reporte:
            reporte = state.get_reporte()

    Attributes:
        _storage: el objeto de almacenamiento (``st.session_state`` o ``dict``).
    """

    def __init__(self, storage: Any) -> None:
        """
        Args:
            storage: objeto tipo dict. En producción ``st.session_state``.
                En tests un ``dict`` normal.
        """
        self._storage = storage

    # ------------------------- Reporte completo ------------------------- #

    def get_reporte(self) -> ReporteCompleto | None:
        """Devuelve el ``ReporteCompleto`` actual o ``None``."""
        return self._storage.get(_KEY_REPORTE)

    def set_reporte(self, reporte: ReporteCompleto | None) -> None:
        """Guarda el ``ReporteCompleto``."""
        self._storage[_KEY_REPORTE] = reporte

    @property
    def hay_reporte(self) -> bool:
        return self.get_reporte() is not None

    # ------------------------- Reporte de partido ----------------------- #

    def get_partido(self) -> ReportePartido | None:
        """Devuelve el ``ReportePartido`` actual o ``None``."""
        return self._storage.get(_KEY_PARTIDO)

    def set_partido(self, partido: ReportePartido | None) -> None:
        """Guarda el ``ReportePartido``."""
        self._storage[_KEY_PARTIDO] = partido

    @property
    def hay_partido(self) -> bool:
        return self.get_partido() is not None

    # ------------------------- Configuraciones -------------------------- #

    def get_config_pruebas(self) -> ConfiguracionPruebas:
        """Devuelve la ``ConfiguracionPruebas`` actual (o default)."""
        return self._storage.get(_KEY_CONFIG_PRUEBAS) or ConfiguracionPruebas()

    def set_config_pruebas(self, config: ConfiguracionPruebas) -> None:
        self._storage[_KEY_CONFIG_PRUEBAS] = config

    def get_config_partido(self):
        """Devuelve la ``ConfiguracionPartido`` actual (o default)."""
        from src.simulacion.futbol import ConfiguracionPartido

        return self._storage.get(_KEY_CONFIG_PARTIDO) or ConfiguracionPartido()

    def set_config_partido(self, config) -> None:
        self._storage[_KEY_CONFIG_PARTIDO] = config

    # ------------------------- Utilidades ------------------------------- #

    def limpiar_todo(self) -> None:
        """Borra todos los datos (reporte, partido, configs)."""
        for key in (
            _KEY_REPORTE,
            _KEY_PARTIDO,
            _KEY_CONFIG_PRUEBAS,
            _KEY_CONFIG_PARTIDO,
            _KEY_ULTIMA_GENERACION,
        ):
            self._storage.pop(key, None)

    def limpiar_partido(self) -> None:
        """Borra solo el reporte de partido (mantiene números y pruebas)."""
        self._storage.pop(_KEY_PARTIDO, None)

    def resumen_estado(self) -> dict[str, bool]:
        """Devuelve un dict con el estado booleano (útil para debug/tests)."""
        return {
            "hay_reporte": self.hay_reporte,
            "hay_partido": self.hay_partido,
        }
