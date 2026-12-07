"""Tests de src.ui.utils (los que no dependen de Streamlit)."""


from src.estadistica.base import ResultadoPrueba
from src.ui.utils import _serializar_detalles, formatear_resultado

# --------------------------------------------------------------------------- #
# formatear_resultado
# --------------------------------------------------------------------------- #

class TestFormatearResultado:
    def test_pasa(self):
        r = ResultadoPrueba(
            nombre="X", estadistico=1.0, valor_p=0.8234, alpha=0.05, resultado="PASA"
        )
        assert formatear_resultado(r) == "PASA (p = 0.8234)"

    def test_falla(self):
        r = ResultadoPrueba(
            nombre="X", estadistico=1.0, valor_p=0.0012, alpha=0.05, resultado="FALLA"
        )
        assert formatear_resultado(r) == "FALLA (p = 0.0012)"

    def test_p_valor_cero(self):
        r = ResultadoPrueba(
            nombre="X", estadistico=1.0, valor_p=0.0, alpha=0.05, resultado="FALLA"
        )
        assert formatear_resultado(r) == "FALLA (p = 0.0000)"


# --------------------------------------------------------------------------- #
# _serializar_detalles
# --------------------------------------------------------------------------- #

class TestSerializarDetalles:
    def test_valores_primitivos(self):
        d = {"a": 1, "b": 2.5, "c": "texto", "d": True, "e": None}
        assert _serializar_detalles(d) == d

    def test_lista_de_primitivos(self):
        d = {"a": [1, 2, 3]}
        assert _serializar_detalles(d) == {"a": [1, 2, 3]}

    def test_dict_anidado(self):
        d = {"a": {"b": 1, "c": [1, 2]}}
        assert _serializar_detalles(d) == {"a": {"b": 1, "c": [1, 2]}}

    def test_objeto_no_serializable_a_string(self):
        class Custom:
            def __str__(self):
                return "custom"

        d = {"a": Custom()}
        assert _serializar_detalles(d) == {"a": "custom"}

    def test_lista_con_dict(self):
        d = {"a": [{"x": 1}, {"y": 2}]}
        resultado = _serializar_detalles(d)
        assert resultado == {"a": [{"x": 1}, {"y": 2}]}

    def test_tuple_a_lista(self):
        d = {"a": (1, 2, 3)}
        assert _serializar_detalles(d) == {"a": [1, 2, 3]}


# --------------------------------------------------------------------------- #
# Nota: mostrar_advertencias y mostrar_resultado_prueba dependen de Streamlit.
# No se testean aquí (requerirían `streamlit run` o mocking).
# Se validan en el test manual (smoke test).
# --------------------------------------------------------------------------- #
