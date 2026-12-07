"""Tests de la simulación de fútbol."""

import numpy as np
import pytest

from src.simulacion.futbol import (
    ConfiguracionPartido,
    EventoPartido,
    simular_partido,
)

# --------------------------------------------------------------------------- #
# ConfiguracionPartido
# --------------------------------------------------------------------------- #

class TestConfiguracionPartido:
    def test_defaults(self):
        c = ConfiguracionPartido()
        assert c.nombre_local == "Equipo Local"
        assert c.nombre_visitante == "Equipo Visitante"
        assert c.prob_remate_local == 30.0
        assert c.prob_gol_local == 40.0
        assert c.prob_remate_visitante == 25.0
        assert c.prob_gol_visitante == 35.0
        assert c.total_minutos == 90

    def test_custom_valido(self):
        c = ConfiguracionPartido(
            nombre_local="A", nombre_visitante="B",
            prob_remate_local=50.0, prob_gol_local=60.0,
            prob_remate_visitante=40.0, prob_gol_visitante=70.0,
            total_minutos=45,
        )
        assert c.nombre_local == "A"
        assert c.total_minutos == 45

    def test_probabilidad_fuera_rango(self):
        with pytest.raises(ValueError, match="entre 0 y 100"):
            ConfiguracionPartido(prob_remate_local=150.0)
        with pytest.raises(ValueError, match="entre 0 y 100"):
            ConfiguracionPartido(prob_gol_visitante=-10.0)

    def test_probabilidad_no_numerica(self):
        with pytest.raises(TypeError):
            ConfiguracionPartido(prob_remate_local="30")

    def test_total_minutos_invalido(self):
        with pytest.raises(ValueError, match="al menos 1"):
            ConfiguracionPartido(total_minutos=0)
        with pytest.raises(TypeError):
            ConfiguracionPartido(total_minutos=90.5)

    def test_nombre_vacio(self):
        with pytest.raises(ValueError):
            ConfiguracionPartido(nombre_local="")
        with pytest.raises(ValueError):
            ConfiguracionPartido(nombre_visitante="   ")


# --------------------------------------------------------------------------- #
# simular_partido
# --------------------------------------------------------------------------- #

class TestSimularPartidoBasico:
    def test_simula_minutos_completos(self):
        # 90 minutos * 2 = 180 números
        numeros = np.random.default_rng(42).uniform(0, 1, 180)
        r = simular_partido(numeros)
        assert r.estadisticas["minutos_simulados"] == 90
        assert len(r.eventos) == 90
        assert len(r.numeros_utilizados) == 180

    def test_todos_los_numeros_en_rango(self):
        numeros = np.random.default_rng(42).uniform(0, 1, 180)
        r = simular_partido(numeros)
        assert all(0.0 <= x < 1.0 for x in r.numeros_utilizados)

    def test_reproducible(self):
        numeros = np.random.default_rng(42).uniform(0, 1, 180)
        r1 = simular_partido(numeros)
        r2 = simular_partido(numeros)
        assert r1.marcador == r2.marcador
        assert len(r1.eventos) == len(r2.eventos)

    def test_marcador_coherente_con_eventos(self):
        numeros = np.random.default_rng(42).uniform(0, 1, 180)
        r = simular_partido(numeros)
        goles_local = sum(1 for e in r.eventos if e.tipo == "gol" and e.equipo == "local")
        goles_visitante = sum(1 for e in r.eventos if e.tipo == "gol" and e.equipo == "visitante")
        assert goles_local == r.estadisticas["goles_local"]
        assert goles_visitante == r.estadisticas["goles_visitante"]
        assert r.marcador == f"{goles_local}-{goles_visitante}"

    def test_resultado_final_coherente(self):
        numeros = np.random.default_rng(42).uniform(0, 1, 180)
        r = simular_partido(numeros)
        gl, gv = r.estadisticas["goles_local"], r.estadisticas["goles_visitante"]
        if gl > gv:
            assert "Victoria" in r.resultado_final and "Local" in r.resultado_final
        elif gv > gl:
            assert "Victoria" in r.resultado_final and "Visitante" in r.resultado_final
        else:
            assert r.resultado_final == "Empate"


class TestSimularPartidoDeterminista:
    """Con probabilidades conocidas, controlamos el resultado exacto."""

    def test_sin_remates(self):
        # prob_remate=0 → nunca hay remate, todo es posesión
        config = ConfiguracionPartido(
            prob_remate_local=0.0, prob_remate_visitante=0.0,
            total_minutos=10,
        )
        numeros = [0.5] * 20
        r = simular_partido(numeros, config)
        assert r.marcador == "0-0"
        assert r.estadisticas["remates_local"] == 0
        assert r.estadisticas["remates_visitante"] == 0
        assert all(e.tipo == "posesion" for e in r.eventos)

    def test_todos_los_remates_son_gol(self):
        # prob_remate=100, prob_gol=100 → siempre gol
        config = ConfiguracionPartido(
            prob_remate_local=100.0, prob_gol_local=100.0,
            prob_remate_visitante=100.0, prob_gol_visitante=100.0,
            total_minutos=10,
        )
        numeros = [0.5] * 20
        r = simular_partido(numeros, config)
        # 10 minutos → 5 posesiones local + 5 visitante → 5 goles cada uno
        assert r.marcador == "5-5"
        assert all(e.tipo == "gol" for e in r.eventos)
        assert r.estadisticas["minutos_con_gol"] == [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

    def test_remate_sin_gol(self):
        # prob_remate=100, prob_gol=0 → siempre remate fallado
        config = ConfiguracionPartido(
            prob_remate_local=100.0, prob_gol_local=0.0,
            prob_remate_visitante=100.0, prob_gol_visitante=0.0,
            total_minutos=10,
        )
        numeros = [0.5] * 20
        r = simular_partido(numeros, config)
        assert r.marcador == "0-0"
        assert all(e.tipo == "remate_fallado" for e in r.eventos)
        assert r.estadisticas["remates_local"] == 5
        assert r.estadisticas["remates_visitante"] == 5

    def test_posesion_alterna(self):
        config = ConfiguracionPartido(
            prob_remate_local=0.0, prob_remate_visitante=0.0,
            total_minutos=6,
        )
        numeros = [0.5] * 12
        r = simular_partido(numeros, config)
        equipos = [e.equipo for e in r.eventos]
        assert equipos == ["local", "visitante", "local", "visitante", "local", "visitante"]


class TestSimularPartidoNumerosInsuficientes:
    def test_menos_pares_que_minutos(self):
        config = ConfiguracionPartido(total_minutos=90)
        numeros = [0.5] * 20  # solo 10 minutos
        r = simular_partido(numeros, config)
        assert r.estadisticas["minutos_simulados"] == 10
        assert r.estadisticas["minutos_solicitados"] == 90
        assert any("insuficientes" in a for a in r.advertencias)

    def test_numeros_impares(self):
        numeros = [0.5] * 21  # impar
        r = simular_partido(numeros)
        assert len(r.numeros_utilizados) == 20  # se ignoró el último
        assert any("impar" in a for a in r.advertencias)

    def test_vacio_error(self):
        with pytest.raises(ValueError, match="vacía"):
            simular_partido([])

    def test_fuera_de_rango_error(self):
        with pytest.raises(ValueError, match=r"\[0, 1\)"):
            simular_partido([1.5] * 20)


class TestReportePartido:
    def test_tiene_todas_las_claves(self):
        numeros = np.random.default_rng(42).uniform(0, 1, 180)
        r = simular_partido(numeros)
        claves_esperadas = {
            "goles_local", "goles_visitante",
            "remates_local", "remates_visitante",
            "posesiones_local", "posesiones_visitante",
            "efectividad_local", "efectividad_visitante",
            "minutos_con_gol", "minutos_simulados", "minutos_solicitados",
        }
        assert set(r.estadisticas.keys()) == claves_esperadas

    def test_agregar_advertencia_sin_duplicados(self):
        numeros = [0.5] * 20
        r = simular_partido(numeros)
        r.agregar_advertencia("test")
        r.agregar_advertencia("test")
        assert r.advertencias.count("test") == 1

    def test_evento_tiene_todos_los_campos(self):
        numeros = np.random.default_rng(42).uniform(0, 1, 180)
        r = simular_partido(numeros)
        e = r.eventos[0]
        assert isinstance(e, EventoPartido)
        assert 1 <= e.minuto <= 90
        assert e.equipo in ("local", "visitante")
        assert e.tipo in ("gol", "remate_fallado", "posesion")
        assert e.descripcion
        assert 0 <= e.num_remate <= 100
        assert 0 <= e.num_gol <= 100
        assert "-" in e.marcador

    def test_marcador_progresa_correctamente(self):
        # Fuerza 1 gol cada 2 minutos
        config = ConfiguracionPartido(
            prob_remate_local=100.0, prob_gol_local=100.0,
            prob_remate_visitante=100.0, prob_gol_visitante=100.0,
            total_minutos=4,
        )
        numeros = [0.5] * 8
        r = simular_partido(numeros, config)
        marcadores = [e.marcador for e in r.eventos]
        assert marcadores == ["1-0", "1-1", "2-1", "2-2"]
