"""Tests del tab de fútbol (lógica pura)."""

import numpy as np
import pytest

from src.simulacion.futbol import ConfiguracionPartido, simular_partido


@pytest.fixture
def numeros_180():
    return list(np.random.default_rng(42).uniform(0, 1, 180))


class TestConfiguracionPartidoDesdeFormulario:
    def test_config_default(self):
        config = ConfiguracionPartido()
        assert config.total_minutos == 90
        assert config.nombre_local == "Equipo Local"

    def test_config_custom(self):
        config = ConfiguracionPartido(
            nombre_local="A",
            nombre_visitante="B",
            prob_remate_local=50.0,
            prob_gol_local=60.0,
            prob_remate_visitante=40.0,
            prob_gol_visitante=70.0,
            total_minutos=45,
        )
        assert config.total_minutos == 45


class TestSimulacionEnTab:
    def test_simula_y_produce_reporte(self, numeros_180):
        config = ConfiguracionPartido()
        reporte = simular_partido(numeros_180, config)
        assert reporte.marcador
        assert len(reporte.eventos) == 90
        assert reporte.configuracion is config

    def test_reproducible(self, numeros_180):
        config = ConfiguracionPartido()
        r1 = simular_partido(numeros_180, config)
        r2 = simular_partido(numeros_180, config)
        assert r1.marcador == r2.marcador

    def test_probabilidades_altas_generan_muchos_goles(self):
        config = ConfiguracionPartido(
            prob_remate_local=100.0, prob_gol_local=100.0,
            prob_remate_visitante=100.0, prob_gol_visitante=100.0,
            total_minutos=10,
        )
        reporte = simular_partido([0.5] * 20, config)
        assert reporte.estadisticas["goles_local"] == 5
        assert reporte.estadisticas["goles_visitante"] == 5

    def test_probabilidades_cero_generan_cero_goles(self):
        config = ConfiguracionPartido(
            prob_remate_local=0.0, prob_remate_visitante=0.0,
            total_minutos=90,
        )
        reporte = simular_partido([0.5] * 180, config)
        assert reporte.estadisticas["goles_local"] == 0
        assert reporte.estadisticas["goles_visitante"] == 0
        assert reporte.marcador == "0-0"


class TestEventosGoles:
    def test_goles_filtrados(self, numeros_180):
        config = ConfiguracionPartido()
        reporte = simular_partido(numeros_180, config)
        goles = [e for e in reporte.eventos if e.tipo == "gol"]
        assert len(goles) == reporte.estadisticas["goles_local"] + reporte.estadisticas["goles_visitante"]

    def test_goles_tienen_marcador(self, numeros_180):
        config = ConfiguracionPartido()
        reporte = simular_partido(numeros_180, config)
        goles = [e for e in reporte.eventos if e.tipo == "gol"]
        for g in goles:
            assert "-" in g.marcador
            assert g.minuto > 0
