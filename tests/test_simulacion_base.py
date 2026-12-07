"""Tests de ConfiguracionPruebas y ReporteCompleto."""

import pytest

from src.estadistica.base import ResultadoPrueba
from src.generadores.base import InfoGeneracion
from src.simulacion.base import (
    NOMBRES_PRUEBAS,
    ConfiguracionPruebas,
    ReporteCompleto,
)


class TestConfiguracionPruebas:
    def test_defaults(self):
        c = ConfiguracionPruebas()
        assert c.pruebas == list(NOMBRES_PRUEBAS)
        assert c.alpha == 0.05
        assert c.k_frecuencia == 10
        assert c.k_series == 5
        assert c.digitos_poker == 5
        assert c.periodo_max == 0

    def test_pruebas_custom(self):
        c = ConfiguracionPruebas(pruebas=["promedios", "frecuencia"])
        assert c.pruebas == ["promedios", "frecuencia"]

    def test_prueba_desconocida_error(self):
        with pytest.raises(ValueError, match="Pruebas desconocidas"):
            ConfiguracionPruebas(pruebas=["promedios", "inventada"])

    def test_lista_vacia_valida(self):
        # Correr cero pruebas es válido (pipeline sin pruebas)
        c = ConfiguracionPruebas(pruebas=[])
        assert c.pruebas == []

    def test_lista_default_no_se_comparte(self):
        # Evita mutable default compartido
        c1 = ConfiguracionPruebas()
        c2 = ConfiguracionPruebas()
        c1.pruebas.append("xxx")
        assert "xxx" not in c2.pruebas


def _resultado(nombre: str, pasa: bool) -> ResultadoPrueba:
    return ResultadoPrueba(
        nombre=nombre,
        estadistico=1.0,
        valor_p=0.5 if pasa else 0.01,
        alpha=0.05,
        resultado="PASA" if pasa else "FALLA",
    )


def _info() -> InfoGeneracion:
    return InfoGeneracion(n_solicitado=100, n_generado=100)


class TestReporteCompleto:
    def test_creacion_minima(self):
        r = ReporteCompleto(
            numeros=[0.5] * 100,
            info_generacion=_info(),
            calidad={"calidad": "ALTA"},
        )
        assert len(r.numeros) == 100
        assert r.resultados == {}
        assert r.pruebas_omitidas == {}
        assert r.resumen.total == 0
        assert r.advertencias == []

    def test_agregar_advertencia_sin_duplicados(self):
        r = ReporteCompleto(
            numeros=[0.5] * 100,
            info_generacion=_info(),
            calidad={},
        )
        r.agregar_advertencia("hola")
        r.agregar_advertencia("hola")
        assert r.advertencias == ["hola"]

    def test_pruebas_ejecutadas_preserva_orden(self):
        cfg = ConfiguracionPruebas(pruebas=["promedios", "frecuencia", "poker"])
        r = ReporteCompleto(
            numeros=[0.5] * 100,
            info_generacion=_info(),
            calidad={},
            configuracion=cfg,
            resultados={
                "promedios": _resultado("Promedios", True),
                "poker": _resultado("Poker", False),
            },
        )
        # frecuencia no está en resultados → no se incluye
        assert r.pruebas_ejecutadas == ["promedios", "poker"]

    def test_hubo_omisiones(self):
        r = ReporteCompleto(
            numeros=[0.5] * 100,
            info_generacion=_info(),
            calidad={},
            pruebas_omitidas={"series": "n insuficiente"},
        )
        assert r.hubo_omisiones is True

    def test_hubo_omisiones_false(self):
        r = ReporteCompleto(
            numeros=[0.5] * 100,
            info_generacion=_info(),
            calidad={},
        )
        assert r.hubo_omisiones is False
