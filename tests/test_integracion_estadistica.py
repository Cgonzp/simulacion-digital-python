"""Integración: las 5 pruebas sobre muestras conocidas + ResumenPruebas."""

import numpy as np
import pytest

from src.estadistica import (
    ResultadoPrueba,
    ResumenPruebas,
    prueba_frecuencia,
    prueba_kolmogorov_smirnov,
    prueba_poker,
    prueba_promedios,
    prueba_series,
)


@pytest.fixture
def muestra_uniforme_10000():
    # n grande + semilla estable → menos ruido estadístico
    return np.random.default_rng(42).uniform(0, 1, 10_000)


@pytest.fixture
def todas_las_pruebas(muestra_uniforme_10000):
    return [
        prueba_promedios(muestra_uniforme_10000),
        prueba_frecuencia(muestra_uniforme_10000),
        prueba_series(muestra_uniforme_10000),
        prueba_kolmogorov_smirnov(muestra_uniforme_10000),
        prueba_poker(muestra_uniforme_10000),
    ]


class TestIntegracion:
    def test_todas_devuelven_resultado_prueba(self, todas_las_pruebas):
        assert len(todas_las_pruebas) == 5
        for r in todas_las_pruebas:
            assert isinstance(r, ResultadoPrueba)

    def test_todas_tienen_nombre_estadistico_valor_p(self, todas_las_pruebas):
        for r in todas_las_pruebas:
            assert isinstance(r.nombre, str) and r.nombre
            assert isinstance(r.estadistico, float)
            assert isinstance(r.valor_p, float)
            assert 0 <= r.valor_p <= 1

    def test_mayoria_pasa_con_muestra_uniforme(self, todas_las_pruebas):
        # Con α=0.05, P(al menos un fallo por azar) ≈ 22.6%.
        # Exigir "al menos 4 de 5 pasan" es estadísticamente robusto.
        fallos = [r for r in todas_las_pruebas if not r.pasa]
        assert len(fallos) <= 1, (
            f"Demasiados fallos por azar: {[(r.nombre, r.valor_p) for r in fallos]}"
        )

    def test_resumen_agrega_todas(self, todas_las_pruebas):
        resumen = ResumenPruebas()
        resumen.agregar_muchos(todas_las_pruebas)
        assert resumen.total == 5
        # No exigimos 5/5; sí que la tasa de éxito sea >= 0.8
        assert resumen.tasa_exito >= 0.8

    def test_resumen_con_fallos(self, todas_las_pruebas):
        # Forzamos un fallo artificial para validar la API de ResumenPruebas
        resumen = ResumenPruebas()
        fallo = ResultadoPrueba(
            nombre="Fallo simulado",
            estadistico=99.0,
            valor_p=0.001,
            alpha=0.05,
            resultado="FALLA",
        )
        resumen.agregar(fallo)
        assert resumen.total == 1
        assert resumen.fallan == 1
        assert "Fallo simulado" in resumen.nombres_fallidos()

        # Añadimos una prueba que pase para verificar mezcla
        exito = ResultadoPrueba(
            nombre="Éxito simulado",
            estadistico=1.0,
            valor_p=0.5,
            alpha=0.05,
            resultado="PASA",
        )
        resumen.agregar(exito)
        assert resumen.total == 2
        assert resumen.pasan == 1
        assert resumen.fallan == 1
        assert resumen.tasa_exito == 0.5

    def test_alpha_custom_a_todas(self, muestra_uniforme_10000):
        for funcion in (
            prueba_promedios,
            prueba_frecuencia,
            prueba_series,
            prueba_kolmogorov_smirnov,
            prueba_poker,
        ):
            r = funcion(muestra_uniforme_10000, alpha=0.01)
            assert r.alpha == 0.01

    def test_muestra_sesgada_falla_al_menos_una(self):
        # Muestra con media 0.9: promedios y KS deberían fallar
        rng = np.random.default_rng(7)
        muestra = rng.uniform(0.85, 1.0, 2000)
        resultados = [
            prueba_promedios(muestra),
            prueba_kolmogorov_smirnov(muestra),
        ]
        assert any(not r.pasa for r in resultados)
