"""Verifica que los 5 generadores comparten el contrato de GeneradorBase."""

import pytest

from src.generadores import (
    GeneradorBase,
    GeneradorCompuestoMultiplicativo,
    GeneradorCongruencialAditivo,
    GeneradorCongruencialMixto,
    GeneradorCongruencialMultiplicativo,
    GeneradorFibonacciRetrasado,
)


@pytest.fixture(params=[
    GeneradorCongruencialMixto(1, 5, 3, 16),
    GeneradorCongruencialMultiplicativo(3, 7, 11),
    GeneradorCongruencialAditivo([1, 2, 3], 100),
    GeneradorFibonacciRetrasado([1, 2, 3], 100),
    GeneradorCompuestoMultiplicativo(2, 3, 16, 15),
])
def generador(request):
    return request.param


class TestContrato:
    def test_hereda_generador_base(self, generador):
        assert isinstance(generador, GeneradorBase)

    def test_generar_devuelve_tupla(self, generador):
        resultado = generador.generar(10)
        assert isinstance(resultado, tuple)
        assert len(resultado) == 2

    def test_numeros_en_rango(self, generador):
        nums, _ = generador.generar(50)
        assert all(0.0 <= x < 1.0 for x in nums)

    def test_info_tiene_campos_esperados(self, generador):
        _, info = generador.generar(5)
        assert hasattr(info, "n_solicitado")
        assert hasattr(info, "n_generado")
        assert hasattr(info, "advertencias")
        assert hasattr(info, "extra")

    def test_reproducible(self):
        # Misma configuración → misma salida
        for clase, args in [
            (GeneradorCongruencialMixto, (1, 5, 3, 16)),
            (GeneradorCongruencialMultiplicativo, (3, 7, 11)),
            (GeneradorCongruencialAditivo, ([1, 2, 3], 100)),
            (GeneradorFibonacciRetrasado, ([1, 2, 3], 100)),
            (GeneradorCompuestoMultiplicativo, (2, 3, 16, 15)),
        ]:
            g1 = clase(*args)
            g2 = clase(*args)
            assert g1.generar(20)[0] == g2.generar(20)[0], f"Falla en {clase.__name__}"

    def test_analizar_periodo_devuelve_dict(self, generador):
        r = generador.analizar_periodo(max_estados=10_000)
        assert isinstance(r, dict)
        assert "periodo" in r
        assert "exacto" in r

    def test_n_cero(self, generador):
        nums, info = generador.generar(0)
        assert nums == []
        assert info.n_generado == 0
