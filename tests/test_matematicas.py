"""Tests de las utilidades matemáticas puras."""

import pytest

from src.utils.matematicas import (
    calcular_orden,
    cumple_hull_dobell,
    es_potencia_de_dos,
    es_primo,
    es_raiz_primitiva,
    euler_phi,
    factores_unicos,
    factorizar,
    gcd,
    mcm,
    simular_periodo_mixto,
)

# ----------------------------- gcd / mcm ---------------------------------- #

class TestGcdMcm:
    def test_gcd_basico(self):
        assert gcd(12, 18) == 6
        assert gcd(17, 5) == 1
        assert gcd(-12, 18) == 6
        assert gcd(0, 5) == 5
        assert gcd(0, 0) == 0

    def test_mcm_basico(self):
        assert mcm(4, 6) == 12
        assert mcm(7, 13) == 91
        assert mcm(0, 5) == 0
        assert mcm(5, 0) == 0

    def test_mcm_gcd_relacion(self):
        # gcd(a,b) * lcm(a,b) == |a*b|
        for a, b in [(4, 6), (12, 18), (7, 5)]:
            assert gcd(a, b) * mcm(a, b) == a * b


# ------------------------------- factorizar -------------------------------- #

class TestFactorizar:
    def test_casos_conocidos(self):
        assert factorizar(1) == [1]
        assert factorizar(2) == [2]
        assert factorizar(12) == [2, 2, 3]
        assert factorizar(97) == [97]
        assert factorizar(360) == [2, 2, 2, 3, 3, 5]

    def test_error_n_menor_que_1(self):
        with pytest.raises(ValueError):
            factorizar(0)
        with pytest.raises(ValueError):
            factorizar(-5)

    def test_producto_reconstruye(self):
        for n in [2, 12, 97, 360, 1024, 99991]:
            prod = 1
            for p in factorizar(n):
                prod *= p
            assert prod == n

    def test_factores_unicos(self):
        assert factores_unicos(12) == [2, 3]
        assert factores_unicos(1) == [1]
        assert factores_unicos(360) == [2, 3, 5]


# -------------------------------- es_primo --------------------------------- #

class TestEsPrimo:
    @pytest.mark.parametrize("n", [2, 3, 5, 7, 11, 13, 97, 7919])
    def test_primos(self, n):
        assert es_primo(n) is True

    @pytest.mark.parametrize("n", [-5, 0, 1, 4, 6, 9, 100, 7917])
    def test_no_primos(self, n):
        assert es_primo(n) is False


# -------------------------------- euler_phi -------------------------------- #

class TestEulerPhi:
    def test_casos_conocidos(self):
        assert euler_phi(1) == 1
        assert euler_phi(2) == 1
        assert euler_phi(9) == 6
        assert euler_phi(10) == 4
        assert euler_phi(16) == 8
        assert euler_phi(97) == 96  # primo → n-1

    def test_error(self):
        with pytest.raises(ValueError):
            euler_phi(0)


# ----------------------------- calcular_orden ------------------------------ #

class TestCalcularOrden:
    def test_ordenes_conocidos(self):
        # Mod 7: 2^3=8≡1 → orden 3; 3^6≡1 → orden 6
        assert calcular_orden(2, 7) == 3
        assert calcular_orden(3, 7) == 6
        # Mod 5: 2^4=16≡1 → orden 4
        assert calcular_orden(2, 5) == 4
        # Mod 8: 3^2=9≡1 → orden 2
        assert calcular_orden(3, 8) == 2

    def test_no_coprimos_devuelve_cero(self):
        assert calcular_orden(2, 4) == 0
        assert calcular_orden(6, 9) == 0

    def test_a_igual_uno(self):
        assert calcular_orden(1, 7) == 1

    def test_respeta_max_iter(self):
        # Con un max_iter insuficiente debe devolver 0 en lugar de colgarse
        assert calcular_orden(3, 7, max_iter=2) == 0

    def test_no_se_cuelga_con_m_grande(self):
        import time
        inicio = time.perf_counter()

        # Caso 1: a y m NO coprimos → devuelve 0 inmediatamente
        assert calcular_orden(2, 2**32) == 0

        # Caso 2: a y m coprimos, pero orden grande → debe respetar max_iter
        # (2^32 = 4294967296; orden de 3 módulo 2^32 es 2^30 ≈ 1.07e9)
        resultado = calcular_orden(3, 2**32, max_iter=1000)
        assert resultado == 0  # no se encontró en 1000 iteraciones

        duracion = time.perf_counter() - inicio
        assert duracion < 1.0, f"Tardó {duracion:.2f}s — ¿se colgó?"


# --------------------------- es_raiz_primitiva ----------------------------- #

class TestRaizPrimitiva:
    def test_casos_conocidos(self):
        assert es_raiz_primitiva(3, 7) is True
        assert es_raiz_primitiva(2, 7) is False
        # 2 es raíz primitiva módulo 5
        assert es_raiz_primitiva(2, 5) is True
        # 4 no lo es (4^2=16≡1)
        assert es_raiz_primitiva(4, 5) is False

    def test_no_coprimos(self):
        assert es_raiz_primitiva(2, 4) is False

    def test_m_pequeno(self):
        assert es_raiz_primitiva(2, 1) is False
        assert es_raiz_primitiva(2, 0) is False


# -------------------------- cumple_hull_dobell ----------------------------- #

class TestHullDobell:
    def test_caso_completo(self):
        # Ejemplo clásico: a=5, c=3, m=16 → período completo
        ok, msgs = cumple_hull_dobell(a=5, c=3, m=16)
        assert ok is True
        assert any("gcd(c, m) = 1: True" in m for m in msgs)
        assert any("4|(a-1): True" in m for m in msgs)

    def test_falla_cond1(self):
        # c y m no coprimos
        ok, _ = cumple_hull_dobell(a=5, c=4, m=16)
        assert ok is False

    def test_falla_cond2(self):
        # a-1 no divisible por 2
        ok, _ = cumple_hull_dobell(a=4, c=3, m=16)
        assert ok is False

    def test_falla_cond3(self):
        # m=8 (div por 4), a-1=2 no divisible por 4 → falla cond3
        ok, _ = cumple_hull_dobell(a=3, c=1, m=8)
        assert ok is False

    def test_m_impar_sin_cond3(self):
        # m=9 (no div por 4). a=4, c=1: gcd(1,9)=1; a-1=3 divisible por 3.
        ok, _ = cumple_hull_dobell(a=4, c=1, m=9)
        assert ok is True


# ------------------------- es_potencia_de_dos ------------------------------ #

class TestPotenciaDeDos:
    @pytest.mark.parametrize("m", [1, 2, 4, 8, 16, 1024, 2**32])
    def test_si(self, m):
        assert es_potencia_de_dos(m) is True

    @pytest.mark.parametrize("m", [0, -1, 3, 5, 6, 100, 1023])
    def test_no(self, m):
        assert es_potencia_de_dos(m) is False


# ---------------------- simular_periodo_mixto ------------------------------ #

class TestSimularPeriodoMixto:
    def test_periodo_completo_16(self):
        # a=5, c=3, m=16 cumple Hull-Dobell → período 16
        assert simular_periodo_mixto(5, 3, 16, semilla=1) == 16

    def test_periodo_completo_9(self):
        assert simular_periodo_mixto(4, 1, 9, semilla=1) == 9

    def test_ciclo_corto(self):
        # a=1, c=1, m=4 → 0→1→2→3→0 período 4
        assert simular_periodo_mixto(1, 1, 4, semilla=0) == 4

    def test_max_iter_se_respeta(self):
        # No debería colgarse ni pasar de max_iter
        resultado = simular_periodo_mixto(5, 3, 16, semilla=1, max_iter=5)
        assert resultado <= 5

    def test_error_m_cero(self):
        with pytest.raises(ValueError):
            simular_periodo_mixto(5, 3, 0, semilla=1)
