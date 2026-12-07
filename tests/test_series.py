"""Tests de prueba_series."""

import numpy as np
import pytest

from src.estadistica.base import ResultadoPrueba
from src.estadistica.series import prueba_series


class TestSeries:
    def test_uniforme_pasa(self):
        rng = np.random.default_rng(42)
        muestra = rng.uniform(0, 1, 1000)
        r = prueba_series(muestra)
        assert isinstance(r, ResultadoPrueba)
        assert r.nombre == "Prueba de series"
        assert r.resultado == "PASA"
        assert r.grados_libertad == 24  # k=5 → 25-1

    def test_correlacion_falla(self):
        # Serie con fuerte autocorrelación: X_{i+1} = X_i
        base = np.random.default_rng(1).uniform(0, 1, 500)
        muestra = np.repeat(base, 2)[:1000]
        r = prueba_series(muestra)
        assert r.resultado == "FALLA"

    def test_k_pequeno_error(self):
        with pytest.raises(ValueError, match="al menos 2"):
            prueba_series([0.5] * 1000, k=1)

    def test_n_insuficiente(self):
        # k=5 → 25 celdas × 5 = 125 pares → n >= 126
        with pytest.raises(ValueError, match="al menos 125"):
            prueba_series([0.5] * 100, k=5)

    def test_k_custom(self):
        rng = np.random.default_rng(3)
        muestra = rng.uniform(0, 1, 500)
        r = prueba_series(muestra, k=3)
        assert r.grados_libertad == 8  # 9-1
        assert r.detalles["k"] == 3

    def test_detalles(self):
        rng = np.random.default_rng(3)
        muestra = rng.uniform(0, 1, 500)
        r = prueba_series(muestra, k=3)
        assert "frecuencias_observadas" in r.detalles
        assert "total_pares" in r.detalles
        assert r.detalles["total_pares"] == 499

    def test_suma_frecuencias_igual_pares(self):
        rng = np.random.default_rng(11)
        muestra = rng.uniform(0, 1, 500)
        r = prueba_series(muestra)
        total = sum(sum(fila) for fila in r.detalles["frecuencias_observadas"])
        assert total == 499
