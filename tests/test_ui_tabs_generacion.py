"""
Tests del tab de generación.

Nota: los tests que dependen de Streamlit (render) no se pueden ejecutar
en modo headless sin mocking. Aquí testeamos la lógica pura extraída.
"""


from src.simulacion import ejecutar_simulacion
from src.ui.state import AppState
from src.ui.tabs.generacion import _serializar_para_json

# --------------------------------------------------------------------------- #
# _serializar_para_json
# --------------------------------------------------------------------------- #

class TestSerializarParaJson:
    def test_primitivos(self):
        assert _serializar_para_json(1) == 1
        assert _serializar_para_json(1.5) == 1.5
        assert _serializar_para_json("texto") == "texto"
        assert _serializar_para_json(True) is True
        assert _serializar_para_json(None) is None

    def test_dict_anidado(self):
        d = {"a": 1, "b": {"c": 2}}
        assert _serializar_para_json(d) == {"a": 1, "b": {"c": 2}}

    def test_lista_con_dicts(self):
        lista = [{"x": 1}, {"y": 2}]
        assert _serializar_para_json(lista) == [{"x": 1}, {"y": 2}]

    def test_objeto_a_string(self):
        class Custom:
            def __str__(self):
                return "custom"

        assert _serializar_para_json(Custom()) == "custom"

    def test_set_a_lista(self):
        resultado = _serializar_para_json({1, 2, 3})
        # set no es dict ni list → se serializa a str
        assert isinstance(resultado, str)


# --------------------------------------------------------------------------- #
# Tab completo (mock de Streamlit) — opcional
# --------------------------------------------------------------------------- #

class TestTabGeneracionLogica:
    """Tests de la lógica del tab sin invocar Streamlit."""

    def test_state_hay_reporte_tras_generar(self):
        from src.generadores import GeneradorCongruencialMixto

        storage = {}
        state = AppState(storage)
        assert state.hay_reporte is False

        g = GeneradorCongruencialMixto(1, 1664525, 1013904223, 2**32)
        reporte = ejecutar_simulacion(g, 500)
        state.set_reporte(reporte)
        assert state.hay_reporte is True

    def test_reporte_tiene_datos_para_tab(self):
        from src.generadores import GeneradorCongruencialMixto

        g = GeneradorCongruencialMixto(1, 1664525, 1013904223, 2**32)
        reporte = ejecutar_simulacion(g, 500)
        # Lo que el tab necesita
        assert reporte.numeros
        assert reporte.info_generacion is not None
        assert reporte.calidad is not None
        assert len(reporte.resultados) > 0
