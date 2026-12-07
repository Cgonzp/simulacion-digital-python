
from src.generadores.multiplicativo import GeneradorCongruencialMultiplicativo


class TestMultiplicativo:
    def test_potencia_de_dos_condiciones(self):
        # m=16 (k=4), a=5 (≡5 mod 8), semilla=1 (impar) → período 2^(4-2)=4
        g = GeneradorCongruencialMultiplicativo(semilla=1, a=5, m=16)
        cond = g.verificar_condiciones_periodo_maximo()
        assert cond["tipo_modulo"] == "potencia de 2"
        assert cond["periodo_maximo"] == 4

    def test_periodo_garantizado_teorico(self):
        g = GeneradorCongruencialMultiplicativo(semilla=1, a=5, m=16)
        r = g.analizar_periodo()
        assert r["periodo"] == 4
        assert r["exacto"] is True

    def test_modulo_primo_raiz_primitiva(self):
        # m=7 (primo), a=3 (raíz primitiva), semilla=2 → período 6
        g = GeneradorCongruencialMultiplicativo(semilla=2, a=3, m=7)
        cond = g.verificar_condiciones_periodo_maximo()
        assert cond["tipo_modulo"] == "primo"
        assert cond["periodo_maximo"] == 6

    def test_advertencia_semilla_cero(self):
        g = GeneradorCongruencialMultiplicativo(semilla=0, a=5, m=16)
        _, info = g.generar(5)
        assert any("Semilla" in a and "0" in a for a in info.advertencias)

    def test_advertencia_a_cero(self):
        g = GeneradorCongruencialMultiplicativo(semilla=1, a=0, m=16)
        _, info = g.generar(3)
        assert any("a = 0" in a for a in info.advertencias)

    def test_advertencia_a_uno(self):
        g = GeneradorCongruencialMultiplicativo(semilla=1, a=1, m=16)
        _, info = g.generar(3)
        assert any("a = 1" in a for a in info.advertencias)

    def test_generar(self):
        g = GeneradorCongruencialMultiplicativo(3, 7, 11)
        nums, info = g.generar(10)
        assert len(nums) == 10
        assert all(0 <= x < 1 for x in nums)

    def test_reproducible(self):
        g1 = GeneradorCongruencialMultiplicativo(3, 7, 11)
        g2 = GeneradorCongruencialMultiplicativo(3, 7, 11)
        assert g1.generar(5)[0] == g2.generar(5)[0]
