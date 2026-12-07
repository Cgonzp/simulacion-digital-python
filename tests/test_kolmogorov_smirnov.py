"""Tests de prueba_kolmogorov_smirnov."""

import numpy as np
import pytest

from src.estadistica.base import ResultadoPrueba
from src.estadistica.kolmogorov_smirnov import prueba_kolmogorov_smirnov


class TestKolmogorovSmirnov:
    def test_uniforme_pasa(self):
        rng = np.random.default_rng(42)
        muestra = rng.uniform(0, 1, 1000)
        r = prueba_kolmogorov_smirnov(muestra)
        assert isinstance(r, ResultadoPrueba)
        assert r.nombre == "Kolmogorov-Smirnov"
        assert r.resultado == "PASA"
        assert r.estadistico >= 0
        assert 0 <= r.valor_p <= 1

    def test_desplazada_falla(self):
        # Media 0.9 → la CDF empírica se aleja mucho de Uniforme(0,1)
        rng = np.random.default_rng(1)
        muestra = rng.uniform(0.8, 1.0, 500)
        r = prueba_kolmogorov_smirnov(muestra)
        assert r.resultado == "FALLA"

    def test_n_insuficiente(self):
        with pytest.raises(ValueError, match="al menos 30"):
            prueba_kolmogorov_smirnov([0.5] * 10)

    def test_d_mas_y_d_menos_en_detalles(self):
        rng = np.random.default_rng(3)
        muestra = rng.uniform(0, 1, 200)
        r = prueba_kolmogorov_smirnov(muestra)
        assert "d_mas" in r.detalles
        assert "d_menos" in r.detalles
        # D = max(d_mas, d_menos) ≈ estadistico
        assert r.estadistico == pytest.approx(
            max(r.detalles["d_mas"], r.detalles["d_menos"]), abs=1e-9
        )

    def test_advierte_n_pequeno(self):
        rng = np.random.default_rng(3)
        muestra = rng.uniform(0, 1, 50)  # 50 < 100 pero >= 30
        r = prueba_kolmogorov_smirnov(muestra)
        assert any("n < 100" in a for a in r.advertencias)

    def test_no_advierte_n_grande(self):
        rng = np.random.default_rng(3)
        muestra = rng.uniform(0, 1, 200)
        r = prueba_kolmogorov_smirnov(muestra)
        assert r.advertencias == []

    def test_valor_critico_positivo(self):
        rng = np.random.default_rng(3)
        muestra = rng.uniform(0, 1, 100)
        r = prueba_kolmogorov_smirnov(muestra)
        assert r.valor_critico > 0
