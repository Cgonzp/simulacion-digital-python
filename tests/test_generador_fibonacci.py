import pytest

from src.generadores.fibonacci import GeneradorFibonacciRetrasado


class TestFibonacci:
    def test_suma(self):
        g = GeneradorFibonacciRetrasado([1, 2, 3], m=100, operacion="suma")
        nums, _ = g.generar(3)
        # X_1 = (3+1)=4, X_2=(4+2)=6, X_3=(6+3)=9
        assert nums == pytest.approx([0.04, 0.06, 0.09])

    def test_resta(self):
        g = GeneradorFibonacciRetrasado([1, 2, 3], m=100, operacion="resta")
        nums, _ = g.generar(1)
        # X_1 = (3-1) = 2
        assert nums == pytest.approx([0.02])

    def test_multiplicacion(self):
        g = GeneradorFibonacciRetrasado([1, 2, 3], m=100, operacion="multiplicacion")
        nums, _ = g.generar(1)
        # X_1 = (3*1) = 3
        assert nums == pytest.approx([0.03])

    def test_operacion_invalida(self):
        with pytest.raises(ValueError):
            GeneradorFibonacciRetrasado([1, 2], m=10, operacion="division")

    def test_advertencia_mult_cero(self):
        g = GeneradorFibonacciRetrasado([0, 1], m=10, operacion="multiplicacion")
        _, info = g.generar(3)
        assert any("colapsar" in a for a in info.advertencias)

    def test_requiere_k_2(self):
        with pytest.raises(ValueError):
            GeneradorFibonacciRetrasado([1], m=10)

    def test_reproducible(self):
        g1 = GeneradorFibonacciRetrasado([1, 2, 3], 100)
        g2 = GeneradorFibonacciRetrasado([1, 2, 3], 100)
        assert g1.generar(5)[0] == g2.generar(5)[0]
