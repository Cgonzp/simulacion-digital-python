
from src.generadores.compuesto import GeneradorCompuestoMultiplicativo


class TestCompuesto:
    def test_generar(self):
        g = GeneradorCompuestoMultiplicativo(
            semilla1=2, semilla2=3, m1=16, m2=15
        )
        nums, info = g.generar(10)
        assert len(nums) == 10
        assert info.extra["modulo_combinacion"] == 15
        assert all(0 <= x < 1 for x in nums)

    def test_periodo_par_y_salida(self):
        g = GeneradorCompuestoMultiplicativo(
            semilla1=2, semilla2=3, m1=16, m2=15
        )
        r = g.analizar_periodo(max_estados=10_000)
        assert "periodo_par" in r
        assert "periodo_salida" in r
        assert r["periodo_par"]["exacto"] is True
        assert r["periodo_salida"]["exacto"] is True

    def test_periodo_salida_puede_ser_menor(self):
        # Caso degenerado: a1=1, a2=1 → ambos constantes
        g = GeneradorCompuestoMultiplicativo(
            semilla1=5, semilla2=7, m1=16, m2=15, a1=1, a2=1
        )
        r = g.analizar_periodo()
        # Con a=1, ambos estados son constantes → período 1
        assert r["periodo_par"]["periodo"] == 1
        assert r["periodo_salida"]["periodo"] == 1

    def test_advertencia_gcd(self):
        g = GeneradorCompuestoMultiplicativo(
            semilla1=2, semilla2=3, m1=16, m2=15, a1=4, a2=3
        )
        _, info = g.generar(3)
        assert any("gcd(a1, m1)" in a for a in info.advertencias)

    def test_advertencia_semilla_cero(self):
        g = GeneradorCompuestoMultiplicativo(
            semilla1=0, semilla2=3, m1=16, m2=15
        )
        _, info = g.generar(3)
        assert any("semilla1" in a for a in info.advertencias)

    def test_reproducible(self):
        g1 = GeneradorCompuestoMultiplicativo(2, 3, 16, 15)
        g2 = GeneradorCompuestoMultiplicativo(2, 3, 16, 15)
        assert g1.generar(5)[0] == g2.generar(5)[0]
