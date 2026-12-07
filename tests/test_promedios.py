"""Tests de prueba_promedios."""

import numpy as np
import pytest

from src.estadistica.base import ResultadoPrueba
from src.estadistica.promedios import prueba_promedios


class TestPromedios:
    def test_uniforme_pasa(self):
        rng = np.random.default_rng(42)
        muestra = rng.uniform(0, 1, 1000)
        r = prueba_promedios(muestra)
        assert isinstance(r, ResultadoPrueba)
        assert r.nombre == "Prueba de promedios"
        assert r.n == 1000
        assert r.resultado == "PASA"

    def test_media_desplazada_falla(self):
        rng = np.random.default_rng(42)
        muestra = rng.uniform(0.7, 1.0, 1000)  # media ~0.85
        r = prueba_promedios(muestra)
        assert r.resultado == "FALLA"
        assert r.detalles["media"] > 0.7

    def test_n_insuficiente(self):
        with pytest.raises(ValueError, match="al menos 30"):
            prueba_promedios([0.5] * 10)

    def test_alpha_invalido(self):
        with pytest.raises(ValueError):
            prueba_promedios([0.5] * 100, alpha=0.0)

    def test_detalles_incluidos(self):
        muestra = [0.5] * 100
        r = prueba_promedios(muestra)
        assert "media" in r.detalles
        assert "intervalo_confianza" in r.detalles
        assert r.detalles["media"] == pytest.approx(0.5)
        assert r.detalles["media_esperada"] == 0.5

    def test_intervalo_contiene_media(self):
        muestra = [0.5] * 100
        r = prueba_promedios(muestra)
        li, ls = r.detalles["intervalo_confianza"]
        assert li <= r.detalles["media"] <= ls

    def test_valor_critico_positivo(self):
        muestra = [0.5] * 100
        r = prueba_promedios(muestra)
        assert r.valor_critico > 0
