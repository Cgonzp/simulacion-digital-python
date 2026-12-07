"""Tests de prueba_poker con 3, 4 y 5 dígitos."""

import numpy as np
import pytest

from src.estadistica.base import ResultadoPrueba
from src.estadistica.poker import (
    PROBABILIDADES,
    _clasificar_mano,
    _patron_a_categoria,
    prueba_poker,
)


class TestClasificacion:
    def test_todos_diferentes(self):
        assert _clasificar_mano("12345") == "todos_diferentes"
        assert _clasificar_mano("123") == "todos_diferentes"
        assert _clasificar_mano("1234") == "todos_diferentes"

    def test_un_par(self):
        assert _clasificar_mano("11234") == "un_par"
        assert _clasificar_mano("112") == "un_par"

    def test_dos_pares(self):
        assert _clasificar_mano("11223") == "dos_pares"
        assert _clasificar_mano("1122") == "dos_pares"

    def test_tercia(self):
        assert _clasificar_mano("11123") == "tercia"
        assert _clasificar_mano("1112") == "tercia"

    def test_full(self):
        assert _clasificar_mano("11122") == "full"

    def test_poker(self):
        assert _clasificar_mano("11112") == "poker"
        assert _clasificar_mano("1111") == "poker"

    def test_quintilla(self):
        assert _clasificar_mano("11111") == "quintilla"

    def test_patron_desconocido_error(self):
        with pytest.raises(ValueError):
            _patron_a_categoria((1, 2))  # suma 3 pero no es un patrón válido


class TestPoker5:
    def test_uniforme_pasa(self):
        rng = np.random.default_rng(42)
        muestra = rng.uniform(0, 1, 2000)
        r = prueba_poker(muestra, digitos=5)
        assert isinstance(r, ResultadoPrueba)
        assert "5 dígitos" in r.nombre
        assert r.resultado == "PASA"
        assert r.n == 2000

    def test_n_insuficiente(self):
        with pytest.raises(ValueError, match="al menos 100"):
            prueba_poker([0.12345] * 50)

    def test_digitos_invalido(self):
        with pytest.raises(ValueError, match="digitos debe ser"):
            prueba_poker([0.5] * 200, digitos=6)  # type: ignore[arg-type]

    def test_detalles_completos(self):
        rng = np.random.default_rng(3)
        muestra = rng.uniform(0, 1, 2000)
        r = prueba_poker(muestra, digitos=5)
        assert r.detalles["digitos"] == 5
        assert "frecuencias_observadas" in r.detalles
        assert "frecuencias_esperadas" in r.detalles
        assert "grupos" in r.detalles
        assert "probabilidades_teoricas" in r.detalles
        assert set(r.detalles["probabilidades_teoricas"]) == set(
            PROBABILIDADES[5].keys()
        )


class TestPoker4:
    def test_uniforme_pasa(self):
        rng = np.random.default_rng(42)
        muestra = rng.uniform(0, 1, 2000)
        r = prueba_poker(muestra, digitos=4)
        assert "4 dígitos" in r.nombre
        assert r.resultado == "PASA"

    def test_probabilidades_suman_uno(self):
        assert sum(PROBABILIDADES[4].values()) == pytest.approx(1.0)


class TestPoker3:
    def test_uniforme_pasa(self):
        rng = np.random.default_rng(42)
        muestra = rng.uniform(0, 1, 2000)
        r = prueba_poker(muestra, digitos=3)
        assert "3 dígitos" in r.nombre
        assert r.resultado == "PASA"

    def test_probabilidades_suman_uno(self):
        assert sum(PROBABILIDADES[3].values()) == pytest.approx(1.0)


class TestProbabilidades:
    def test_5_digitos_suman_uno(self):
        assert sum(PROBABILIDADES[5].values()) == pytest.approx(1.0)

    def test_4_digitos_suman_uno(self):
        assert sum(PROBABILIDADES[4].values()) == pytest.approx(1.0)

    def test_3_digitos_suman_uno(self):
        assert sum(PROBABILIDADES[3].values()) == pytest.approx(1.0)

    def test_todas_positivas(self):
        for digitos in (3, 4, 5):
            for cat, p in PROBABILIDADES[digitos].items():
                assert p > 0, f"{digitos} {cat} tiene p={p}"
