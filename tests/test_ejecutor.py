"""Tests de las 4 funciones del ejecutor."""

import numpy as np
import pytest

from src.estadistica import ResultadoPrueba
from src.generadores import (
    GeneradorCongruencialAditivo,
    GeneradorCongruencialMixto,
    GeneradorCongruencialMultiplicativo,
)
from src.simulacion import (
    ConfiguracionPruebas,
    ReporteCompleto,
    construir_resumen,
    correr_pruebas,
    ejecutar_simulacion,
    generar_y_validar,
)


@pytest.fixture
def generador_mixto():
    # m=2^32, Hull-Dobell completo → período enorme
    return GeneradorCongruencialMixto(1, 1664525, 1013904223, 2**32)


@pytest.fixture
def generador_multiplicativo():
    return GeneradorCongruencialMultiplicativo(1, 1664525, 2**32)


@pytest.fixture
def generador_aditivo():
    return GeneradorCongruencialAditivo([1, 2, 3, 4, 5], 2**32)


# --------------------------------------------------------------------------- #
# generar_y_validar
# --------------------------------------------------------------------------- #

class TestGenerarYValidar:
    def test_genera_n_numeros(self, generador_mixto):
        r = generar_y_validar(generador_mixto, 1000)
        assert len(r.numeros) == 1000
        assert r.info_generacion.n_generado == 1000
        assert all(0 <= x < 1 for x in r.numeros)

    def test_sin_pruebas_ejecutadas(self, generador_mixto):
        r = generar_y_validar(generador_mixto, 1000)
        assert r.resultados == {}
        assert r.pruebas_omitidas == {}
        assert r.resumen.total == 0

    def test_calidad_alta(self, generador_mixto):
        r = generar_y_validar(generador_mixto, 1000)
        assert r.calidad["calidad"] == "ALTA"

    def test_calidad_baja_con_periodo_pequeno(self):
        # m=16 → período 16; pedimos 100 → ratio 6.25
        g = GeneradorCongruencialMixto(1, 5, 3, 16)
        r = generar_y_validar(g, 100)
        assert r.calidad["calidad"] in ("MEDIA", "BAJA")
        assert any("supera" in a for a in r.calidad["advertencias"])

    def test_usa_periodo_del_generador_si_config_no_lo_da(self):
        g = GeneradorCongruencialMixto(1, 5, 3, 16)  # período 16 garantizado
        r = generar_y_validar(g, 10)
        # Como el período es 16 y n=10, ratio 0.625 → ALTA
        assert r.calidad["calidad"] == "ALTA"

    def test_usa_periodo_de_config_si_se_da(self):
        g = GeneradorCongruencialMixto(1, 5, 3, 16)
        cfg = ConfiguracionPruebas(periodo_max=10)
        r = generar_y_validar(g, 20, cfg)  # 20 > 10 → BAJA
        assert r.calidad["calidad"] == "BAJA"

    def test_advertencias_del_generador_se_propagan(self):
        g = GeneradorCongruencialMixto(1, 5, 0, 16)  # c=0 → advertencia
        r = generar_y_validar(g, 10)
        assert any("c = 0" in a for a in r.advertencias)

    def test_config_default(self, generador_mixto):
        r = generar_y_validar(generador_mixto, 100)
        assert r.configuracion is not None
        assert r.configuracion.alpha == 0.05


# --------------------------------------------------------------------------- #
# correr_pruebas
# --------------------------------------------------------------------------- #

class TestCorrerPruebas:
    def test_todas_las_pruebas_con_muestra_suficiente(self):
        numeros = list(np.random.default_rng(42).uniform(0, 1, 2000))
        cfg = ConfiguracionPruebas()
        resultados, omitidas = correr_pruebas(numeros, cfg)
        assert len(resultados) == 5
        assert omitidas == {}
        for r in resultados.values():
            assert isinstance(r, ResultadoPrueba)

    def test_solo_pruebas_seleccionadas(self):
        numeros = list(np.random.default_rng(42).uniform(0, 1, 2000))
        cfg = ConfiguracionPruebas(pruebas=["promedios", "frecuencia"])
        resultados, omitidas = correr_pruebas(numeros, cfg)
        assert set(resultados.keys()) == {"promedios", "frecuencia"}
        assert omitidas == {}

    def test_pruebas_omitidas_por_n_insuficiente(self):
        # n=50: promedios OK (>=30), frecuencia OK (>=50),
        #       series OMITIDA (<126), ks OK (>=30), poker OMITIDA (<100)
        numeros = list(np.random.default_rng(42).uniform(0, 1, 50))
        cfg = ConfiguracionPruebas()
        resultados, omitidas = correr_pruebas(numeros, cfg)
        # Verificamos cada prueba
        assert "series" in omitidas
        assert "poker" in omitidas
        assert "series" not in resultados
        assert "poker" not in resultados
        # Las 3 que sí corren
        assert {"promedios", "frecuencia", "kolmogorov_smirnov"} <= set(resultados.keys())

    def test_todas_omitidas_con_n_muy_pequeno(self):
        numeros = [0.5] * 5
        cfg = ConfiguracionPruebas()
        resultados, omitidas = correr_pruebas(numeros, cfg)
        assert resultados == {}
        assert len(omitidas) == 5

    def test_alpha_custom(self):
        numeros = list(np.random.default_rng(42).uniform(0, 1, 2000))
        cfg = ConfiguracionPruebas(pruebas=["promedios"], alpha=0.01)
        resultados, _ = correr_pruebas(numeros, cfg)
        assert resultados["promedios"].alpha == 0.01

    def test_digitos_poker_custom(self):
        numeros = list(np.random.default_rng(42).uniform(0, 1, 2000))
        cfg = ConfiguracionPruebas(pruebas=["poker"], digitos_poker=3)
        resultados, _ = correr_pruebas(numeros, cfg)
        assert resultados["poker"].detalles["digitos"] == 3


# --------------------------------------------------------------------------- #
# construir_resumen
# --------------------------------------------------------------------------- #

class TestConstruirResumen:
    def test_vacio(self):
        r = construir_resumen({}, {})
        assert r.total == 0
        assert r.pasan == 0

    def test_solo_cuenta_resultados_ejecutados(self):
        def _r(nombre, pasa):
            return ResultadoPrueba(
                nombre=nombre,
                estadistico=1.0,
                valor_p=0.5 if pasa else 0.01,
                alpha=0.05,
                resultado="PASA" if pasa else "FALLA",
            )

        resultados = {
            "promedios": _r("Promedios", True),
            "frecuencia": _r("Frecuencia", False),
        }
        omitidas = {"series": "n insuficiente"}
        r = construir_resumen(resultados, omitidas)
        assert r.total == 2
        assert r.pasan == 1
        assert r.fallan == 1
        assert "series" not in r.nombres_fallidos()  # no cuenta como falla

    def test_sin_omitidas(self):
        def _r(nombre, pasa):
            return ResultadoPrueba(
                nombre=nombre,
                estadistico=1.0,
                valor_p=0.5 if pasa else 0.01,
                alpha=0.05,
                resultado="PASA" if pasa else "FALLA",
            )

        resultados = {"promedios": _r("Promedios", True)}
        r = construir_resumen(resultados)
        assert r.total == 1
        assert r.pasan == 1


# --------------------------------------------------------------------------- #
# ejecutar_simulacion (pipeline completo)
# --------------------------------------------------------------------------- #

class TestEjecutarSimulacion:
    def test_pipeline_completo(self, generador_mixto):
        r = ejecutar_simulacion(generador_mixto, 2000)
        assert isinstance(r, ReporteCompleto)
        assert len(r.numeros) == 2000
        assert len(r.resultados) == 5
        assert r.pruebas_omitidas == {}
        assert r.resumen.total == 5
        assert r.resumen.tasa_exito >= 0.8

    def test_pipeline_con_pruebas_seleccionadas(self, generador_mixto):
        cfg = ConfiguracionPruebas(pruebas=["promedios", "frecuencia"])
        r = ejecutar_simulacion(generador_mixto, 1000, cfg)
        assert set(r.resultados.keys()) == {"promedios", "frecuencia"}

    def test_pipeline_con_muestra_pequena_omite_pruebas(self, generador_mixto):
        cfg = ConfiguracionPruebas()
        r = ejecutar_simulacion(generador_mixto, 50, cfg)
        assert "series" in r.pruebas_omitidas
        assert "series" not in r.resultados

    def test_pipeline_consolida_advertencias_de_pruebas(self, generador_mixto):
        # n=100 → KS con n<100 no, pero con n<1000 avisa que n<100
        cfg = ConfiguracionPruebas(pruebas=["kolmogorov_smirnov"])
        r = ejecutar_simulacion(generador_mixto, 50, cfg)
        # Aunque omitida si n<30; con n=50 sí corre y avisa
        if "kolmogorov_smirnov" in r.resultados:
            assert any("n < 100" in a for a in r.advertencias)

    def test_pipeline_sin_pruebas(self, generador_mixto):
        cfg = ConfiguracionPruebas(pruebas=[])
        r = ejecutar_simulacion(generador_mixto, 100, cfg)  # ← pasar cfg
        assert r.resultados == {}
        assert r.pruebas_omitidas == {}
        assert r.resumen.total == 0

    def test_config_default(self, generador_mixto):
        r = ejecutar_simulacion(generador_mixto, 100)
        assert r.configuracion.alpha == 0.05

    def test_alpha_custom_se_propaga(self, generador_mixto):
        cfg = ConfiguracionPruebas(alpha=0.01, pruebas=["promedios"])
        r = ejecutar_simulacion(generador_mixto, 1000, cfg)
        assert r.resultados["promedios"].alpha == 0.01

    def test_generador_multiplicativo(self, generador_multiplicativo):
        r = ejecutar_simulacion(generador_multiplicativo, 2000)
        assert len(r.resultados) >= 4

    def test_generador_aditivo(self, generador_aditivo):
        r = ejecutar_simulacion(generador_aditivo, 2000)
        assert len(r.resultados) >= 4
