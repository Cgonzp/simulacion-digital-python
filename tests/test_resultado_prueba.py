"""Tests de ResultadoPrueba y construir_resultado."""


from src.estadistica.base import ResultadoPrueba, construir_resultado


class TestResultadoPrueba:
    def test_pasa(self):
        r = ResultadoPrueba(
            nombre="X", estadistico=1.0, valor_p=0.5, alpha=0.05, resultado="PASA"
        )
        assert r.pasa is True

    def test_falla(self):
        r = ResultadoPrueba(
            nombre="X", estadistico=1.0, valor_p=0.01, alpha=0.05, resultado="FALLA"
        )
        assert r.pasa is False

    def test_agregar_advertencia_sin_duplicados(self):
        r = ResultadoPrueba(
            nombre="X", estadistico=1.0, valor_p=0.5, alpha=0.05, resultado="PASA"
        )
        r.agregar_advertencia("hola")
        r.agregar_advertencia("hola")
        assert r.advertencias == ["hola"]

    def test_defaults(self):
        r = ResultadoPrueba(
            nombre="X", estadistico=1.0, valor_p=0.5, alpha=0.05, resultado="PASA"
        )
        assert r.n is None
        assert r.grados_libertad is None
        assert r.valor_critico is None
        assert r.advertencias == []
        assert r.detalles == {}


class TestConstruirResultado:
    def test_pasa_si_p_mayor_alpha(self):
        r = construir_resultado(
            nombre="X", estadistico=1.0, valor_p=0.06, alpha=0.05
        )
        assert r.resultado == "PASA"

    def test_falla_si_p_menor_alpha(self):
        r = construir_resultado(
            nombre="X", estadistico=1.0, valor_p=0.04, alpha=0.05
        )
        assert r.resultado == "FALLA"

    def test_falla_si_p_igual_alpha(self):
        # Regla: FALLA solo si p < alpha; p == alpha → PASA
        r = construir_resultado(
            nombre="X", estadistico=1.0, valor_p=0.05, alpha=0.05
        )
        assert r.resultado == "PASA"

    def test_campos_se_propagan(self):
        r = construir_resultado(
            nombre="X",
            estadistico=2.5,
            valor_p=0.1,
            alpha=0.05,
            valor_critico=3.84,
            n=100,
            grados_libertad=9,
            advertencias=["a"],
            detalles={"k": 10},
        )
        assert r.estadistico == 2.5
        assert r.valor_critico == 3.84
        assert r.n == 100
        assert r.grados_libertad == 9
        assert r.advertencias == ["a"]
        assert r.detalles == {"k": 10}

    def test_advertencias_y_detalles_no_se_comparten(self):
        # Evita el mutable default compartido
        r1 = construir_resultado(nombre="X", estadistico=1, valor_p=0.5, alpha=0.05)
        r2 = construir_resultado(nombre="X", estadistico=1, valor_p=0.5, alpha=0.05)
        r1.agregar_advertencia("hola")
        r1.detalles["x"] = 1
        assert r2.advertencias == []
        assert r2.detalles == {}
