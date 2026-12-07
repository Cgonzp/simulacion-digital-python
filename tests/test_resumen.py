"""Tests de ResumenPruebas."""

from src.estadistica.base import ResultadoPrueba
from src.estadistica.resumen import ResumenPruebas


def _r(nombre: str, resultado: str) -> ResultadoPrueba:
    return ResultadoPrueba(
        nombre=nombre, estadistico=1.0, valor_p=0.5, alpha=0.05, resultado=resultado
    )


class TestResumenPruebas:
    def test_vacio(self):
        r = ResumenPruebas()
        assert r.total == 0
        assert r.pasan == 0
        assert r.fallan == 0
        assert r.tasa_exito == 0.0
        assert r.todas_pasan is False  # no hay pruebas → False

    def test_agregar_uno(self):
        r = ResumenPruebas()
        r.agregar(_r("A", "PASA"))
        assert r.total == 1
        assert r.pasan == 1
        assert r.fallan == 0
        assert r.tasa_exito == 1.0
        assert r.todas_pasan is True

    def test_mezcla(self):
        r = ResumenPruebas()
        r.agregar_muchos([
            _r("A", "PASA"),
            _r("B", "FALLA"),
            _r("C", "PASA"),
            _r("D", "FALLA"),
        ])
        assert r.total == 4
        assert r.pasan == 2
        assert r.fallan == 2
        assert r.tasa_exito == 0.5
        assert r.todas_pasan is False
        assert set(r.nombres_fallidos()) == {"B", "D"}

    def test_como_dict(self):
        r = ResumenPruebas()
        r.agregar(_r("A", "PASA"))
        r.agregar(_r("B", "FALLA"))
        d = r.como_dict()
        assert d["total"] == 2
        assert d["pasan"] == 1
        assert d["fallan"] == 1
        assert d["tasa_exito"] == 0.5
        assert d["pruebas_fallidas"] == ["B"]
