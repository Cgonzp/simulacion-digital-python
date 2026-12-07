"""Tests de validaciones y diagnóstico de calidad de muestra."""

import numpy as np
import pytest

from src.estadistica.validaciones import (
    validar_alpha,
    validar_entero_positivo,
    validar_muestra,
    validar_n_minimo,
    verificar_calidad_muestra,
)


class TestValidarMuestra:
    def test_lista_valida(self):
        m = validar_muestra([0.1, 0.5, 0.9])
        assert isinstance(m, np.ndarray)
        assert m.dtype == float
        assert len(m) == 3

    def test_array_numpy_valido(self):
        m = validar_muestra(np.array([0.1, 0.5, 0.9]))
        assert m.shape == (3,)

    def test_vacia_error(self):
        with pytest.raises(ValueError, match="vacía"):
            validar_muestra([])

    def test_no_numerico_error(self):
        with pytest.raises(TypeError):
            validar_muestra(["a", "b"])

    def test_nan_error(self):
        with pytest.raises(ValueError, match="finitos"):
            validar_muestra([0.1, float("nan"), 0.3])

    def test_inf_error(self):
        with pytest.raises(ValueError, match="finitos"):
            validar_muestra([0.1, float("inf"), 0.3])

    def test_fuera_de_rango_negativo(self):
        with pytest.raises(ValueError, match=r"\[0, 1\)"):
            validar_muestra([-0.1, 0.5])

    def test_fuera_de_rango_uno(self):
        with pytest.raises(ValueError, match=r"\[0, 1\)"):
            validar_muestra([0.1, 1.0])

    def test_cero_es_valido(self):
        m = validar_muestra([0.0, 0.5])
        assert m[0] == 0.0

    def test_multidimensional_error(self):
        with pytest.raises(ValueError, match="unidimensional"):
            validar_muestra(np.array([[0.1, 0.2], [0.3, 0.4]]))


class TestValidarAlpha:
    def test_alpha_valido(self):
        validar_alpha(0.05)
        validar_alpha(0.01)
        validar_alpha(np.float64(0.1))

    def test_alpha_cero_error(self):
        with pytest.raises(ValueError):
            validar_alpha(0.0)

    def test_alpha_uno_error(self):
        with pytest.raises(ValueError):
            validar_alpha(1.0)

    def test_alpha_negativo_error(self):
        with pytest.raises(ValueError):
            validar_alpha(-0.05)

    def test_alpha_nan_error(self):
        with pytest.raises(ValueError):
            validar_alpha(float("nan"))

    def test_bool_error(self):
        with pytest.raises(TypeError):
            validar_alpha(True)

    def test_string_error(self):
        with pytest.raises(TypeError):
            validar_alpha("0.05")


class TestValidarEnteroPositivo:
    def test_valido(self):
        validar_entero_positivo("k", 5)
        validar_entero_positivo("k", np.int64(5))

    def test_cero_error(self):
        with pytest.raises(ValueError):
            validar_entero_positivo("k", 0)

    def test_negativo_error(self):
        with pytest.raises(ValueError):
            validar_entero_positivo("k", -1)

    def test_bool_error(self):
        with pytest.raises(TypeError):
            validar_entero_positivo("k", True)

    def test_float_error(self):
        with pytest.raises(TypeError):
            validar_entero_positivo("k", 5.0)


class TestValidarNMinimo:
    def test_suficiente(self):
        validar_n_minimo(100, 30, "Promedios")  # no lanza

    def test_insuficiente_error(self):
        with pytest.raises(ValueError, match="Promedios requiere al menos 30"):
            validar_n_minimo(10, 30, "Promedios")

    def test_igual_minimo(self):
        validar_n_minimo(30, 30, "Promedios")  # no lanza


class TestVerificarCalidadMuestra:
    def test_calidad_alta(self):
        r = verificar_calidad_muestra([0.5] * 1000, n_solicitado=1000, periodo_max=10**9)
        assert r["calidad"] == "ALTA"
        assert r["advertencias"] == []

    def test_muestra_truncada(self):
        r = verificar_calidad_muestra([0.5] * 500, n_solicitado=1000, periodo_max=10**9)
        assert r["calidad"] == "MEDIA"
        assert any("500" in a and "1000" in a for a in r["advertencias"])

    def test_cerca_del_periodo(self):
        r = verificar_calidad_muestra([0.5] * 950, n_solicitado=1000, periodo_max=1000)
        assert r["calidad"] == "BAJA"  # 2 advertencias: truncada + cerca
        assert any("90%" in a for a in r["advertencias"])

    def test_supera_periodo(self):
        r = verificar_calidad_muestra([0.5] * 1500, n_solicitado=1000, periodo_max=1000)
        assert r["calidad"] == "BAJA"
        assert any("supera" in a for a in r["advertencias"])

    def test_periodo_desconocido(self):
        r = verificar_calidad_muestra([0.5] * 100, n_solicitado=100, periodo_max=0)
        assert r["ratio_periodo"] is None
        assert r["calidad"] == "ALTA"

    def test_ratio_correcto(self):
        r = verificar_calidad_muestra([0.5] * 500, n_solicitado=1000, periodo_max=1000)
        assert r["ratio_periodo"] == pytest.approx(0.5)

    def test_n_solicitado_no_entero(self):
        with pytest.raises(TypeError):
            verificar_calidad_muestra([0.5], n_solicitado=1.5, periodo_max=10)

    def test_periodo_negativo(self):
        with pytest.raises(ValueError):
            verificar_calidad_muestra([0.5], n_solicitado=1, periodo_max=-1)
