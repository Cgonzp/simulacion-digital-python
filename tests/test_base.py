import numpy as np
import pytest

from src.generadores.base import (
    InfoGeneracion,
    detectar_ciclo,
    validar_entero,
)


class TestValidarEntero:
    def test_acepta_int(self):
        validar_entero("x", 5)
        validar_entero("x", 0, minimo=0)

    def test_acepta_numpy_int(self):
        validar_entero("x", np.int64(5))
        validar_entero("x", np.int32(0), minimo=0)

    def test_rechaza_bool(self):
        with pytest.raises(TypeError):
            validar_entero("x", True)

    def test_rechaza_float(self):
        with pytest.raises(TypeError):
            validar_entero("x", 5.0)

    def test_rechaza_str(self):
        with pytest.raises(TypeError):
            validar_entero("x", "5")

    def test_minimo(self):
        with pytest.raises(ValueError):
            validar_entero("x", -1, minimo=0)


class TestInfoGeneracion:
    def test_defaults(self):
        info = InfoGeneracion(n_solicitado=10, n_generado=10)
        assert info.advertencias == []
        assert info.extra == {}
        assert info.periodo is None

    def test_agregar_advertencia_sin_duplicados(self):
        info = InfoGeneracion(n_solicitado=1, n_generado=1)
        info.agregar_advertencia("hola")
        info.agregar_advertencia("hola")
        assert info.advertencias == ["hola"]


class TestDetectarCiclo:
    def test_ciclo_simple(self):
        # 0 -> 1 -> 2 -> 0 (ciclo de 3 desde el inicio)
        def sig(x): return (x + 1) % 3
        r = detectar_ciclo(0, sig, max_estados=100)
        assert r == {
            "periodo": 3,
            "preperiodo": 0,
            "exacto": True,
            "metodo": "Detección de estados repetidos",
        }

    def test_punto_fijo(self):
        def sig(x): return x
        r = detectar_ciclo(42, sig)
        assert r["periodo"] == 1
        assert r["preperiodo"] == 0

    def test_con_preperiodo(self):
        # 0 -> 1 -> 2 -> 3 -> 2 (entra a ciclo en 2, ciclo 2->3)
        def sig(x):
            return {0: 1, 1: 2, 2: 3, 3: 2}[x]
        r = detectar_ciclo(0, sig, max_estados=100)
        assert r["preperiodo"] == 2
        assert r["periodo"] == 2

    def test_limite_alcanzado(self):
        def sig(x): return x + 1  # sin ciclo
        r = detectar_ciclo(0, sig, max_estados=10)
        assert r["periodo"] is None
        assert r["exacto"] is False
