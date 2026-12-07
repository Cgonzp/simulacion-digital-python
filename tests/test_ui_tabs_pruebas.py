"""Tests del tab de pruebas (lógica pura, sin Streamlit)."""

import pytest

from src.simulacion import ConfiguracionPruebas, construir_resumen, correr_pruebas

# --------------------------------------------------------------------------- #
# Re-ejecución de pruebas (lógica del botón "Re-correr")
# --------------------------------------------------------------------------- #

@pytest.fixture
def numeros_uniformes():
    import numpy as np
    return list(np.random.default_rng(42).uniform(0, 1, 2000))


class TestReejecutarPruebas:
    def test_alpha_custom(self, numeros_uniformes):
        config = ConfiguracionPruebas(alpha=0.01)
        resultados, omitidas = correr_pruebas(numeros_uniformes, config)
        for r in resultados.values():
            assert r.alpha == 0.01

    def test_k_series_bajo_permite_correr(self, numeros_uniformes):
        # Con n=2000, k=5 corre sin problema
        config = ConfiguracionPruebas(k_series=5)
        resultados, omitidas = correr_pruebas(numeros_uniformes, config)
        assert "series" in resultados
        assert "series" not in omitidas

    def test_n_pequena_omite_series(self):
        import numpy as np
        numeros = list(np.random.default_rng(42).uniform(0, 1, 50))
        config = ConfiguracionPruebas(k_series=5)
        resultados, omitidas = correr_pruebas(numeros, config)
        assert "series" in omitidas
        assert "series" not in resultados

    def test_cambio_config_actualiza_resumen(self, numeros_uniformes):
        config1 = ConfiguracionPruebas(pruebas=["promedios"])
        r1, o1 = correr_pruebas(numeros_uniformes, config1)
        res1 = construir_resumen(r1, o1)
        assert res1.total == 1

        config2 = ConfiguracionPruebas(pruebas=["promedios", "frecuencia"])
        r2, o2 = correr_pruebas(numeros_uniformes, config2)
        res2 = construir_resumen(r2, o2)
        assert res2.total == 2

    def test_digitos_poker_custom(self, numeros_uniformes):
        config = ConfiguracionPruebas(digitos_poker=3)
        resultados, _ = correr_pruebas(numeros_uniformes, config)
        assert resultados["poker"].detalles["digitos"] == 3


# --------------------------------------------------------------------------- #
# Feedback de cambios en omitidas
# --------------------------------------------------------------------------- #

class TestFeedbackOmitidas:
    def test_deteccion_nuevas_omitidas(self):
        # Simula: antes corría "series", ahora se omite
        omitidas_antes = set()
        omitidas_despues = {"series"}
        nuevas = omitidas_despues - omitidas_antes
        assert nuevas == {"series"}

    def test_deteccion_omitidas_que_ahora_corren(self):
        omitidas_antes = {"series"}
        omitidas_despues = set()
        ahora_corren = omitidas_antes - omitidas_despues
        assert ahora_corren == {"series"}

    def test_sin_cambios(self):
        omitidas_antes = {"series"}
        omitidas_despues = {"series"}
        assert omitidas_antes - omitidas_despues == set()
        assert omitidas_despues - omitidas_antes == set()


# --------------------------------------------------------------------------- #
# Estructura del reporte para el tab
# --------------------------------------------------------------------------- #

class TestEstructuraReporte:
    def test_reporte_tiene_campos_para_tab(self, numeros_uniformes):
        from src.generadores import GeneradorCongruencialMixto
        from src.simulacion import ejecutar_simulacion

        g = GeneradorCongruencialMixto(1, 1664525, 1013904223, 2**32)
        reporte = ejecutar_simulacion(g, 1000)

        # Lo que el tab necesita
        assert reporte.resultados
        assert reporte.pruebas_omitidas == {}
        assert reporte.resumen.total > 0
        assert reporte.configuracion is not None

    def test_cada_resultado_tiene_metricas(self, numeros_uniformes):
        from src.generadores import GeneradorCongruencialMixto
        from src.simulacion import ejecutar_simulacion

        g = GeneradorCongruencialMixto(1, 1664525, 1013904223, 2**32)
        reporte = ejecutar_simulacion(g, 1000)

        for _nombre, r in reporte.resultados.items():
            assert r.nombre
            assert 0 <= r.valor_p <= 1
            assert r.alpha == 0.05
            assert r.estadistico is not None
