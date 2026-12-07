"""Tests de prueba_frecuencia."""

import numpy as np
import pytest

from src.estadistica.base import ResultadoPrueba
from src.estadistica.frecuencia import prueba_frecuencia


class TestFrecuencia:
    def test_uniforme_pasa(self):
        rng = np.random.default_rng(7)
        muestra = rng.uniform(0, 1, 1000)
        r = prueba_frecuencia(muestra)
        assert isinstance(r, ResultadoPrueba)
        assert r.nombre == "Prueba de frecuencia"
        assert r.resultado == "PASA"
        assert r.grados_libertad == 9  # k=10 → 9 gl

    def test_sesgada_falla(self):
        # Todos los números en [0.0, 0.5) → primera mitad sobrecargada
        muestra = np.random.default_rng(1).uniform(0.0, 0.5, 1000)
        r = prueba_frecuencia(muestra, k=10)
        assert r.resultado == "FALLA"

    def test_k_pequeno_error(self):
        with pytest.raises(ValueError, match="al menos 2"):
            prueba_frecuencia([0.5] * 100, k=1)

    def test_n_insuficiente_para_k(self):
        # k=10 → n >= 50
        with pytest.raises(ValueError, match="al menos 50"):
            prueba_frecuencia([0.5] * 20, k=10)

    def test_k_custom(self):
        rng = np.random.default_rng(3)
        muestra = rng.uniform(0, 1, 500)
        r = prueba_frecuencia(muestra, k=5)
        assert r.grados_libertad == 4
        assert r.detalles["k"] == 5

    def test_detalles(self):
        rng = np.random.default_rng(3)
        muestra = rng.uniform(0, 1, 500)
        r = prueba_frecuencia(muestra, k=5)
        assert "frecuencias_observadas" in r.detalles
        assert len(r.detalles["frecuencias_observadas"]) == 5
        assert sum(r.detalles["frecuencias_observadas"]) == 500

    def test_suma_frecuencias_igual_n(self):
        rng = np.random.default_rng(11)
        muestra = rng.uniform(0, 1, 1000)
        r = prueba_frecuencia(muestra)
        assert sum(r.detalles["frecuencias_observadas"]) == 1000
