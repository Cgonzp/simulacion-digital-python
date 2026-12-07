import pytest

from src.generadores.mixto import GeneradorCongruencialMixto


class TestMixto:
    def test_hull_dobell_completo(self):
        # a=5, c=3, m=16 → período 16
        g = GeneradorCongruencialMixto(semilla=1, a=5, c=3, m=16)
        assert g.verificar_hull_dobell()["periodo_maximo_garantizado"] is True

    def test_periodo_garantizado_por_hull_dobell(self):
        g = GeneradorCongruencialMixto(semilla=1, a=5, c=3, m=16)
        r = g.analizar_periodo()
        assert r["periodo"] == 16
        assert r["exacto"] is True
        assert "Hull-Dobell" in r["metodo"]

    def test_periodo_simulado_cuando_falla_hull_dobell(self):
        # a=4, c=3, m=16 → falla cond2 (a-1=3 no div por 2)
        g = GeneradorCongruencialMixto(semilla=1, a=4, c=3, m=16)
        r = g.analizar_periodo(max_estados=1000)
        assert r["exacto"] is True
        assert r["periodo"] > 0

    def test_generar_n(self):
        g = GeneradorCongruencialMixto(1, 5, 3, 16)
        nums, info = g.generar(10)
        assert len(nums) == 10
        assert info.n_solicitado == 10
        assert info.n_generado == 10
        assert all(0.0 <= x < 1.0 for x in nums)

    def test_reproducible(self):
        g1 = GeneradorCongruencialMixto(1, 5, 3, 16)
        g2 = GeneradorCongruencialMixto(1, 5, 3, 16)
        assert g1.generar(20)[0] == g2.generar(20)[0]

    def test_semilla_se_normaliza(self):
        g = GeneradorCongruencialMixto(semilla=100, a=5, c=3, m=16)
        assert g.semilla == 100 % 16

    def test_semilla_negativa(self):
        g = GeneradorCongruencialMixto(semilla=-1, a=5, c=3, m=16)
        nums, _ = g.generar(5)
        assert all(0.0 <= x < 1.0 for x in nums)

    def test_advertencia_c_cero(self):
        g = GeneradorCongruencialMixto(1, 5, 0, 16)
        _, info = g.generar(3)
        assert any("c = 0" in a for a in info.advertencias)

    def test_error_m_cero(self):
        with pytest.raises(ValueError):
            GeneradorCongruencialMixto(1, 5, 3, 0)

    def test_n_negativo(self):
        g = GeneradorCongruencialMixto(1, 5, 3, 16)
        with pytest.raises(ValueError):
            g.generar(-1)

    def test_n_cero(self):
        g = GeneradorCongruencialMixto(1, 5, 3, 16)
        nums, info = g.generar(0)
        assert nums == []
        assert info.n_generado == 0
