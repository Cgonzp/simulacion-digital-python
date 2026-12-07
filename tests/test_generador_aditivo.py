import pytest

from src.generadores.aditivo import GeneradorCongruencialAditivo


class TestAditivo:
    def test_generar(self):
        g = GeneradorCongruencialAditivo(semillas=[1, 2, 3], m=100)
        nums, info = g.generar(10)
        assert len(nums) == 10
        assert info.extra["retardo"] == 3
        assert all(0 <= x < 1 for x in nums)

    def test_primeros_valores_correctos(self):
        # X_1 = (3 + 1) mod 100 = 4 → 0.04
        # X_2 = (4 + 2) mod 100 = 6 → 0.06
        # X_3 = (6 + 3) mod 100 = 9 → 0.09
        g = GeneradorCongruencialAditivo(semillas=[1, 2, 3], m=100)
        nums, _ = g.generar(3)
        assert nums == pytest.approx([0.04, 0.06, 0.09])

    def test_requiere_k_2(self):
        with pytest.raises(ValueError):
            GeneradorCongruencialAditivo(semillas=[1], m=100)

    def test_advertencia_todas_cero(self):
        g = GeneradorCongruencialAditivo(semillas=[0, 0], m=100)
        _, info = g.generar(3)
        assert any("Todas las semillas son 0" in a for a in info.advertencias)

    def test_periodo_detectado(self):
        # m=10, k=2, semillas [1,2]: 1,2 -> 3 -> 5 -> 8 -> 3 (ciclo 3,5,8)
        g = GeneradorCongruencialAditivo(semillas=[1, 2], m=10)
        r = g.analizar_periodo(max_estados=1000)
        assert r["exacto"] is True
        assert r["periodo"] > 0

    def test_reproducible(self):
        g1 = GeneradorCongruencialAditivo([1, 2, 3], 100)
        g2 = GeneradorCongruencialAditivo([1, 2, 3], 100)
        assert g1.generar(5)[0] == g2.generar(5)[0]
