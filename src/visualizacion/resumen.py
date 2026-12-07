"""
Visualización del resumen de pruebas estadísticas.

Representa ``ResultadoPrueba`` como un gráfico de barras con:
  - Color verde para PASA, rojo para FALLA.
  - Altura = 1 (pasa) o 0 (falla).
  - Etiqueta con el p-valor en cada barra.
  - Título con la tasa de éxito.

Acepta ``ResumenPruebas`` o ``list[ResultadoPrueba]``.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from src.estadistica.base import ResultadoPrueba
from src.estadistica.resumen import ResumenPruebas

# Colores consistentes con el resto del proyecto
COLOR_PASA = "#2ca02c"       # verde
COLOR_FALLA = "#d62728"      # rojo
COLOR_BARRA_BASE = "#cccccc" # gris claro (fondo de las barras)


def _normalizar_a_lista(
    datos: ResumenPruebas | list[ResultadoPrueba],
) -> list[ResultadoPrueba]:
    """
    Convierte ``ResumenPruebas`` o ``list[ResultadoPrueba]`` en lista.

    Raises:
        TypeError: si ``datos`` no es un tipo aceptado.
    """
    if isinstance(datos, ResumenPruebas):
        return list(datos.resultados)
    if isinstance(datos, list):
        for i, item in enumerate(datos):
            if not isinstance(item, ResultadoPrueba):
                raise TypeError(
                    f"El elemento {i} de la lista no es ResultadoPrueba "
                    f"(recibido {type(item).__name__})."
                )
        return list(datos)
    raise TypeError(
        f"Se esperaba ResumenPruebas o list[ResultadoPrueba]; "
        f"recibido {type(datos).__name__}."
    )


def graficar_resumen(
    datos: ResumenPruebas | list[ResultadoPrueba],
) -> Figure:
    """
    Grafica los resultados de las pruebas como barras PASA/FALLA.

    Args:
        datos: ``ResumenPruebas`` o lista de ``ResultadoPrueba``.

    Returns:
        ``matplotlib.figure.Figure`` con el gráfico.

    Raises:
        TypeError: si ``datos`` no es del tipo esperado.
        ValueError: si la lista está vacía.

    Ejemplo:
        >>> from src.estadistica import ResumenPruebas
        >>> from src.simulacion import ejecutar_simulacion
        >>> from src.generadores import GeneradorCongruencialMixto
        >>> g = GeneradorCongruencialMixto(1, 1664525, 1013904223, 2**32)
        >>> reporte = ejecutar_simulacion(g, 2000)
        >>> fig = graficar_resumen(reporte.resumen)  # doctest: +SKIP
    """
    resultados = _normalizar_a_lista(datos)

    if not resultados:
        raise ValueError("No hay resultados para graficar.")

    nombres = [r.nombre for r in resultados]
    valores = [1.0 if r.pasa else 0.0 for r in resultados]
    colores = [COLOR_PASA if r.pasa else COLOR_FALLA for r in resultados]

    figura, eje = plt.subplots(figsize=(max(8, len(nombres) * 1.6), 5))

    posiciones = range(len(nombres))
    barras = eje.bar(posiciones, valores, color=colores, edgecolor="black")

    # Etiqueta con p-valor sobre (o dentro de) cada barra
    for barra, resultado in zip(barras, resultados, strict=True):
        altura = barra.get_height()
        p_valor = resultado.valor_p
        # Si pasa, el p-valor va dentro de la barra (abajo); si falla, arriba
        if resultado.pasa:
            eje.text(
                barra.get_x() + barra.get_width() / 2,
                altura - 0.08,
                f"p={p_valor:.4f}",
                ha="center",
                va="top",
                color="white",
                fontweight="bold",
                fontsize=9,
            )
        else:
            eje.text(
                barra.get_x() + barra.get_width() / 2,
                altura + 0.03,
                f"p={p_valor:.4f}",
                ha="center",
                va="bottom",
                color="black",
                fontweight="bold",
                fontsize=9,
            )

    eje.set_xticks(list(posiciones))
    eje.set_xticklabels(nombres, rotation=20, ha="right")
    eje.set_ylabel("Resultado")
    eje.set_yticks([0, 1])
    eje.set_yticklabels(["FALLA", "PASA"])
    eje.set_ylim(-0.15, 1.25)

    # Título con tasa de éxito
    total = len(resultados)
    pasan = sum(1 for r in resultados if r.pasa)
    tasa = pasan / total if total else 0.0
    eje.set_title(
        f"Resumen de pruebas estadísticas  "
        f"({pasan}/{total} PASA — tasa de éxito {tasa * 100:.1f}%)"
    )

    eje.grid(axis="y", alpha=0.2, zorder=0)
    eje.set_axisbelow(True)

    figura.tight_layout()
    return figura
