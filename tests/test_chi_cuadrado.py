"""Tests del helper chi_cuadrado_bondad."""

import numpy as np
import pytest

from src.estadistica.chi_cuadrado import chi_cuadrado_bondad


class TestChiCuadradoBondad:
    def test_uniforme_perfecta(self):
        # Frecuencias idénticas → χ² = 0, p = 1
        obs = [20, 20, 20, 20, 20]
        esp = [20, 20, 20, 20, 20]
        r = chi_cuadrado_bondad(obs, esp, alpha=0.05, nombre="uniforme perfecta")
        assert r.estadistico == pytest.approx(0.0)
        assert r.valor_p == pytest.approx(1.0)
        assert r.resultado == "PASA"
        assert r.grados_libertad == 4
        assert r.advertencias == []  # esperadas todas >= 5

    def test_desviacion_grande_falla(self):
        # Muy desviado → χ² grande, p pequeño
        obs = [50, 10, 10, 10, 20]
        esp = [20, 20, 20, 20, 20]
        r = chi_cuadrado_bondad(obs, esp, alpha=0.05, nombre="desviada")
        assert r.estadistico > 0
        assert r.valor_p < 0.05
        assert r.resultado == "FALLA"

    def test_advierte_frecuencia_esperada_baja(self):
        obs = [1, 1, 1]
        esp = [1, 1, 1]  # < 5
        r = chi_cuadrado_bondad(obs, esp, alpha=0.05, nombre="pequeña")
        assert any("menor que 5" in a for a in r.advertencias)

    def test_propaga_advertencias_iniciales(self):
        obs = [10, 10, 10]
        esp = [10, 10, 10]
        r = chi_cuadrado_bondad(
            obs, esp, alpha=0.05, nombre="X", advertencias=["previa"]
        )
        assert "previa" in r.advertencias

    def test_detalles_se_propagan(self):
        obs = [10, 10]
        esp = [10, 10]
        r = chi_cuadrado_bondad(
            obs, esp, alpha=0.05, nombre="X", detalles={"k": 2, "extra": "foo"}
        )
        assert r.detalles == {"k": 2, "extra": "foo"}

    def test_n_se_propaga(self):
        r = chi_cuadrado_bondad(
            [10, 10], [10, 10], alpha=0.05, nombre="X", n=20
        )
        assert r.n == 20

    def test_formas_distintas_error(self):
        with pytest.raises(ValueError):
            chi_cuadrado_bondad([10, 10], [10, 10, 10], alpha=0.05, nombre="X")

    def test_menos_de_dos_categorias_error(self):
        with pytest.raises(ValueError):
            chi_cuadrado_bondad([10], [10], alpha=0.05, nombre="X")

    def test_acepta_arrays_numpy(self):
        obs = np.array([10, 10, 10])
        esp = np.array([10, 10, 10])
        r = chi_cuadrado_bondad(obs, esp, alpha=0.05, nombre="X")
        assert r.resultado == "PASA"
