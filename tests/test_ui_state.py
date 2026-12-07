"""Tests de AppState (sin Streamlit, usando dict)."""

import pytest

from src.simulacion import ConfiguracionPruebas, ejecutar_simulacion
from src.simulacion.futbol import ConfiguracionPartido, simular_partido
from src.ui.state import AppState


@pytest.fixture
def storage():
    """Simula st.session_state con un dict."""
    return {}


@pytest.fixture
def state(storage):
    return AppState(storage)


@pytest.fixture
def reporte_completo():
    from src.generadores import GeneradorCongruencialMixto

    g = GeneradorCongruencialMixto(1, 1664525, 1013904223, 2**32)
    return ejecutar_simulacion(g, 200)


@pytest.fixture
def reporte_partido():
    import numpy as np

    numeros = np.random.default_rng(42).uniform(0, 1, 180)
    return simular_partido(numeros)


class TestAppStateReporte:
    def test_sin_reporte(self, state):
        assert state.get_reporte() is None
        assert state.hay_reporte is False

    def test_set_y_get_reporte(self, state, reporte_completo):
        state.set_reporte(reporte_completo)
        assert state.get_reporte() is reporte_completo
        assert state.hay_reporte is True

    def test_set_reporte_none(self, state, reporte_completo):
        state.set_reporte(reporte_completo)
        state.set_reporte(None)
        assert state.hay_reporte is False


class TestAppStatePartido:
    def test_sin_partido(self, state):
        assert state.get_partido() is None
        assert state.hay_partido is False

    def test_set_y_get_partido(self, state, reporte_partido):
        state.set_partido(reporte_partido)
        assert state.get_partido() is reporte_partido
        assert state.hay_partido is True

    def test_limpiar_partido_mantiene_reporte(self, state, reporte_completo, reporte_partido):
        state.set_reporte(reporte_completo)
        state.set_partido(reporte_partido)
        state.limpiar_partido()
        assert state.hay_reporte is True
        assert state.hay_partido is False


class TestAppStateConfiguraciones:
    def test_config_pruebas_default(self, state):
        config = state.get_config_pruebas()
        assert isinstance(config, ConfiguracionPruebas)
        assert config.alpha == 0.05

    def test_set_config_pruebas(self, state):
        nueva = ConfiguracionPruebas(alpha=0.01, k_frecuencia=5)
        state.set_config_pruebas(nueva)
        assert state.get_config_pruebas().alpha == 0.01

    def test_config_partido_default(self, state):
        config = state.get_config_partido()
        assert isinstance(config, ConfiguracionPartido)
        assert config.total_minutos == 90


class TestAppStateLimpiar:
    def test_limpiar_todo(self, state, reporte_completo, reporte_partido):
        state.set_reporte(reporte_completo)
        state.set_partido(reporte_partido)
        state.set_config_pruebas(ConfiguracionPruebas(alpha=0.01))
        state.limpiar_todo()
        assert state.hay_reporte is False
        assert state.hay_partido is False
        assert state.get_config_pruebas().alpha == 0.05  # default

    def test_limpiar_todo_sin_datos(self, state):
        # No debe fallar
        state.limpiar_todo()
        assert state.hay_reporte is False


class TestAppStateResumen:
    def test_resumen_estado_inicial(self, state):
        r = state.resumen_estado()
        assert r == {"hay_reporte": False, "hay_partido": False}

    def test_resumen_estado_con_datos(self, state, reporte_completo):
        state.set_reporte(reporte_completo)
        r = state.resumen_estado()
        assert r["hay_reporte"] is True
        assert r["hay_partido"] is False


class TestAppStateIndependiente:
    def test_dos_states_no_comparten(self):
        # Dos instancias con storages distintos no comparten datos
        s1 = AppState({})
        s2 = AppState({})
        from src.generadores import GeneradorCongruencialMixto
        g = GeneradorCongruencialMixto(1, 1664525, 1013904223, 2**32)
        r = ejecutar_simulacion(g, 200)
        s1.set_reporte(r)
        assert s1.hay_reporte is True
        assert s2.hay_reporte is False
