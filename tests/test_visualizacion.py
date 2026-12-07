"""Tests de la capa de visualización."""

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.figure import Figure

from src.estadistica.base import ResultadoPrueba
from src.estadistica.resumen import ResumenPruebas
from src.simulacion.futbol import (
    ConfiguracionPartido,
    simular_partido,
)
from src.visualizacion.futbol import (
    COLOR_GOL,
    COLOR_LOCAL,
    COLOR_VISITANTE,
    graficar_eventos_partido,
    graficar_evolucion_partido,
)
from src.visualizacion.resumen import graficar_resumen
from src.visualizacion.serie_temporal import graficar_serie_temporal

# Backend sin GUI para tests (no abre ventanas)
matplotlib.use("Agg")


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #

def _resultado(nombre: str, pasa: bool, valor_p: float = 0.5) -> ResultadoPrueba:
    return ResultadoPrueba(
        nombre=nombre,
        estadistico=1.0,
        valor_p=valor_p,
        alpha=0.05,
        resultado="PASA" if pasa else "FALLA",
    )


@pytest.fixture(autouse=True)
def _cerrar_figuras():
    """Cierra todas las figuras de matplotlib tras cada test (evita fugas)."""
    yield
    plt.close("all")


# --------------------------------------------------------------------------- #
# graficar_resumen — acepta ResumenPruebas
# --------------------------------------------------------------------------- #

class TestGraficarResumenConResumenPruebas:
    def test_devuelve_figure(self):
        resumen = ResumenPruebas()
        resumen.agregar(_resultado("Promedios", True))
        fig = graficar_resumen(resumen)
        assert isinstance(fig, Figure)

    def test_varias_pruebas(self):
        resumen = ResumenPruebas()
        resumen.agregar(_resultado("Promedios", True))
        resumen.agregar(_resultado("Frecuencia", False, valor_p=0.01))
        resumen.agregar(_resultado("Series", True))
        fig = graficar_resumen(resumen)
        assert isinstance(fig, Figure)
        # 1 eje con 1 conjunto de barras
        assert len(fig.axes) == 1

    def test_titulo_incluye_tasa_exito(self):
        resumen = ResumenPruebas()
        resumen.agregar(_resultado("A", True))
        resumen.agregar(_resultado("B", False))
        fig = graficar_resumen(resumen)
        titulo = fig.axes[0].get_title()
        assert "1/2 PASA" in titulo
        assert "50.0%" in titulo

    def test_etiquetas_p_valor(self):
        resumen = ResumenPruebas()
        resumen.agregar(_resultado("Promedios", True, valor_p=0.4321))
        resumen.agregar(_resultado("Frecuencia", False, valor_p=0.0123))
        fig = graficar_resumen(resumen)
        textos = [t.get_text() for t in fig.axes[0].texts]
        assert any("p=0.4321" in t for t in textos)
        assert any("p=0.0123" in t for t in textos)


# --------------------------------------------------------------------------- #
# graficar_resumen — acepta list[ResultadoPrueba]
# --------------------------------------------------------------------------- #

class TestGraficarResumenConLista:
    def test_lista_directa(self):
        resultados = [
            _resultado("Promedios", True),
            _resultado("Frecuencia", False, valor_p=0.001),
        ]
        fig = graficar_resumen(resultados)
        assert isinstance(fig, Figure)

    def test_lista_vacia_error(self):
        with pytest.raises(ValueError, match="No hay resultados"):
            graficar_resumen([])

    def test_lista_con_elemento_invalido_error(self):
        with pytest.raises(TypeError, match="no es ResultadoPrueba"):
            graficar_resumen([_resultado("A", True), "no soy un resultado"])

    def test_resumen_vacio_error(self):
        resumen = ResumenPruebas()
        with pytest.raises(ValueError, match="No hay resultados"):
            graficar_resumen(resumen)


# --------------------------------------------------------------------------- #
# graficar_resumen — tipo inválido
# --------------------------------------------------------------------------- #

class TestGraficarResumenTipoInvalido:
    def test_dict_viejo_error(self):
        # El dict viejo ya no se acepta
        with pytest.raises(TypeError, match="Se esperaba ResumenPruebas"):
            graficar_resumen({"pruebas": {}})

    def test_none_error(self):
        with pytest.raises(TypeError):
            graficar_resumen(None)

    def test_string_error(self):
        with pytest.raises(TypeError):
            graficar_resumen("no soy nada")


# --------------------------------------------------------------------------- #
# Colores
# --------------------------------------------------------------------------- #

class TestColores:
    def test_pasa_verde_falla_rojo(self):
        from src.visualizacion.resumen import COLOR_FALLA, COLOR_PASA

        resultados = [
            _resultado("A", True),
            _resultado("B", False),
        ]
        fig = graficar_resumen(resultados)
        barras = fig.axes[0].patches
        assert len(barras) == 2
        assert barras[0].get_facecolor() == matplotlib.colors.to_rgba(COLOR_PASA)
        assert barras[1].get_facecolor() == matplotlib.colors.to_rgba(COLOR_FALLA)


# --------------------------------------------------------------------------- #
# Casos límite
# --------------------------------------------------------------------------- #

class TestCasosLimite:
    def test_una_sola_prueba_pasa(self):
        fig = graficar_resumen([_resultado("Solo", True)])
        assert isinstance(fig, Figure)
        assert "1/1 PASA" in fig.axes[0].get_title()

    def test_una_sola_prueba_falla(self):
        fig = graficar_resumen([_resultado("Solo", False, valor_p=0.001)])
        assert isinstance(fig, Figure)
        assert "0/1 PASA" in fig.axes[0].get_title()

    def test_muchas_pruebas(self):
        resultados = [_resultado(f"Prueba {i}", i % 2 == 0) for i in range(10)]
        fig = graficar_resumen(resultados)
        assert isinstance(fig, Figure)
        assert len(fig.axes[0].patches) == 10

# =========================================================================== #
# VISUALIZACIÓN DE FÚTBOL
# =========================================================================== #


@pytest.fixture
def reporte_partido_completo():
    """Reporte de un partido de 90 minutos con seed fija."""
    numeros = np.random.default_rng(42).uniform(0, 1, 180)
    return simular_partido(numeros)


@pytest.fixture
def reporte_partido_determinista():
    """Partido donde cada minuto es gol (local y visitante)."""
    config = ConfiguracionPartido(
        nombre_local="Barcelona",
        nombre_visitante="Real Madrid",
        prob_remate_local=100.0,
        prob_gol_local=100.0,
        prob_remate_visitante=100.0,
        prob_gol_visitante=100.0,
        total_minutos=10,
    )
    return simular_partido([0.5] * 20, config)


# --------------------------------------------------------------------------- #
# graficar_evolucion_partido
# --------------------------------------------------------------------------- #

class TestGraficarEvolucionPartido:
    def test_devuelve_figure(self, reporte_partido_completo):
        fig = graficar_evolucion_partido(reporte_partido_completo)
        assert isinstance(fig, Figure)

    def test_dos_lineas(self, reporte_partido_completo):
        fig = graficar_evolucion_partido(reporte_partido_completo)
        # 2 líneas (local, visitante) + líneas verticales de goles
        lineas = fig.axes[0].get_lines()
        # Al menos 2 líneas son las series de goles
        assert len(lineas) >= 2

    def test_titulo_incluye_marcador(self, reporte_partido_completo):
        fig = graficar_evolucion_partido(reporte_partido_completo)
        assert reporte_partido_completo.marcador in fig.axes[0].get_title()

    def test_eje_x_empieza_en_cero(self, reporte_partido_completo):
        fig = graficar_evolucion_partido(reporte_partido_completo)
        x_lim = fig.axes[0].get_xlim()
        assert x_lim[0] == 0

    def test_colores_correctos(self, reporte_partido_completo):
        fig = graficar_evolucion_partido(reporte_partido_completo)
        lineas = fig.axes[0].get_lines()
        # Las dos primeras líneas son las series
        assert lineas[0].get_color() == COLOR_LOCAL
        assert lineas[1].get_color() == COLOR_VISITANTE

    def test_partido_determinista(self, reporte_partido_determinista):
        fig = graficar_evolucion_partido(reporte_partido_determinista)
        assert isinstance(fig, Figure)
        # Debe haber 10 marcas verticales (10 goles)
        # Las líneas verticales son axvline → se añaden a get_lines()
        lineas_verticales = [
            ln for ln in fig.axes[0].get_lines()
            if ln.get_linestyle() == "--"
        ]
        assert len(lineas_verticales) == 10

    def test_tipo_invalido(self):
        with pytest.raises(TypeError, match="ReportePartido"):
            graficar_evolucion_partido({"eventos": []})

    def test_reportes_vacio_error(self):
        # Crear reporte sin eventos (caso artificial)
        config = ConfiguracionPartido(total_minutos=1)
        numeros = [0.5] * 2
        reporte = simular_partido(numeros, config)
        # Borrar los eventos para forzar el error
        reporte.eventos = []
        with pytest.raises(ValueError, match="no contiene eventos"):
            graficar_evolucion_partido(reporte)


# --------------------------------------------------------------------------- #
# graficar_eventos_partido
# --------------------------------------------------------------------------- #

class TestGraficarEventosPartido:
    def test_devuelve_figure(self, reporte_partido_completo):
        fig = graficar_eventos_partido(reporte_partido_completo)
        assert isinstance(fig, Figure)

    def test_sin_posesiones_por_defecto(self, reporte_partido_completo):
        fig = graficar_eventos_partido(reporte_partido_completo)
        # Contar colecciones (scatters)
        colecciones = fig.axes[0].collections
        # El número de scatters debe ser = goles + remates fallados
        n_goles = sum(1 for e in reporte_partido_completo.eventos if e.tipo == "gol")
        n_remates = sum(
            1 for e in reporte_partido_completo.eventos if e.tipo == "remate_fallado"
        )
        assert len(colecciones) == n_goles + n_remates

    def test_con_posesiones(self, reporte_partido_completo):
        fig = graficar_eventos_partido(
            reporte_partido_completo, incluir_posesiones=True
        )
        colecciones = fig.axes[0].collections
        # Todos los eventos deben estar dibujados
        assert len(colecciones) == len(reporte_partido_completo.eventos)

    def test_titulo_incluye_marcador(self, reporte_partido_completo):
        fig = graficar_eventos_partido(reporte_partido_completo)
        assert reporte_partido_completo.marcador in fig.axes[0].get_title()

    def test_tiene_leyenda(self, reporte_partido_completo):
        fig = graficar_eventos_partido(reporte_partido_completo)
        leyenda = fig.axes[0].get_legend()
        assert leyenda is not None
        # 2 entradas: Gol + Remate fallado (sin posesiones)
        assert len(leyenda.get_texts()) == 2

    def test_leyenda_con_posesiones_tiene_3(self, reporte_partido_completo):
        fig = graficar_eventos_partido(
            reporte_partido_completo, incluir_posesiones=True
        )
        leyenda = fig.axes[0].get_legend()
        assert len(leyenda.get_texts()) == 3

    def test_partido_determinista_todos_goles(self, reporte_partido_determinista):
        fig = graficar_eventos_partido(reporte_partido_determinista)
        colecciones = fig.axes[0].collections
        # 10 minutos → 10 goles
        assert len(colecciones) == 10

    def test_tipo_invalido(self):
        with pytest.raises(TypeError, match="ReportePartido"):
            graficar_eventos_partido(None)

    def test_colores_scatter(self, reporte_partido_determinista):
        fig = graficar_eventos_partido(reporte_partido_determinista)
        colecciones = fig.axes[0].collections
        # Todos son goles → todos deben ser COLOR_GOL
        color_esperado = matplotlib.colors.to_rgb(COLOR_GOL)
        for col in colecciones:
            color_obtenido = col.get_facecolor()[0][:3]
            assert np.allclose(color_obtenido, color_esperado), (
                f"Color {color_obtenido} != esperado {color_esperado}"
            )


# --------------------------------------------------------------------------- #
# Integración: ambas funciones sobre el mismo reporte
# --------------------------------------------------------------------------- #

class TestIntegracionFutbol:
    def test_ambas_funciones_sobre_mismo_reporte(self, reporte_partido_completo):
        fig_evol = graficar_evolucion_partido(reporte_partido_completo)
        fig_eventos = graficar_eventos_partido(reporte_partido_completo)
        assert isinstance(fig_evol, Figure)
        assert isinstance(fig_eventos, Figure)
        # No deben ser la misma figura
        assert fig_evol is not fig_eventos

    def test_ambas_funciones_sobre_reporte_determinista(
        self, reporte_partido_determinista
    ):
        fig_evol = graficar_evolucion_partido(reporte_partido_determinista)
        fig_eventos = graficar_eventos_partido(reporte_partido_determinista)
        assert isinstance(fig_evol, Figure)
        assert isinstance(fig_eventos, Figure)
# =========================================================================== #
# VISUALIZACIÓN: SERIE TEMPORAL
# =========================================================================== #

class TestGraficarSerieTemporal:
    def test_devuelve_figure(self):
        numeros = np.random.default_rng(42).uniform(0, 1, 1000)
        fig = graficar_serie_temporal(numeros)
        assert isinstance(fig, Figure)

    def test_k_menor_que_n(self):
        numeros = np.random.default_rng(42).uniform(0, 1, 1000)
        fig = graficar_serie_temporal(numeros, k=50)
        assert isinstance(fig, Figure)
        # La línea debe tener 50 puntos
        linea = fig.axes[0].get_lines()[0]
        assert len(linea.get_xdata()) == 50

    def test_k_mayor_que_n(self):
        numeros = np.random.default_rng(42).uniform(0, 1, 50)
        fig = graficar_serie_temporal(numeros, k=200)
        # Solo 50 disponibles
        linea = fig.axes[0].get_lines()[0]
        assert len(linea.get_xdata()) == 50

    def test_titulo_personalizado(self):
        numeros = np.random.default_rng(42).uniform(0, 1, 100)
        fig = graficar_serie_temporal(numeros, titulo="Mi título")
        assert fig.axes[0].get_title() == "Mi título"

    def test_vacia_error(self):
        with pytest.raises(ValueError, match="vacío"):
            graficar_serie_temporal([])

    def test_fuera_rango_error(self):
        with pytest.raises(ValueError, match=r"\[0, 1\)"):
            graficar_serie_temporal([1.5, 0.5])

    def test_k_invalido_error(self):
        with pytest.raises(ValueError, match="al menos 1"):
            graficar_serie_temporal([0.5, 0.5], k=0)

    def test_linea_media_teorica(self):
        numeros = np.random.default_rng(42).uniform(0, 1, 100)
        fig = graficar_serie_temporal(numeros)
        # Debe haber una línea horizontal en y=0.5
        lineas = fig.axes[0].get_lines()
        assert any(
            abs(line.get_ydata()[0] - 0.5) < 1e-6 for line in lineas if len(line.get_ydata()) > 0
        )
