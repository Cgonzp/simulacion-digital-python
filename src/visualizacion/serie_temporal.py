"""
Visualización de la serie temporal de números pseudoaleatorios.

Ayuda a detectar patrones visuales (rachas, ciclos, tendencias) que las
pruebas estadísticas pueden pasar por alto.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure


def graficar_serie_temporal(
    numeros,
    k: int = 200,
    *,
    titulo: str | None = None,
) -> Figure:
    """
    Grafica los primeros ``k`` números como una serie temporal.

    Args:
        numeros: secuencia de números en ``[0, 1)``.
        k: cantidad de números a mostrar (default 200). Si ``k > len(numeros)``,
            se muestran todos.
        titulo: título opcional del gráfico.

    Returns:
        ``matplotlib.figure.Figure`` con la serie + línea de referencia 0.5.

    Raises:
        ValueError: si la muestra está vacía o fuera de ``[0, 1)``.
    """
    datos = np.asarray(numeros, dtype=float)

    if datos.ndim != 1 or datos.size == 0:
        raise ValueError("La muestra debe ser un arreglo unidimensional no vacío.")
    if not np.all(np.isfinite(datos)):
        raise ValueError("La muestra contiene valores no finitos.")
    if np.any((datos < 0) | (datos >= 1)):
        raise ValueError("Los valores deben pertenecer al intervalo [0, 1).")
    if k < 1:
        raise ValueError("k debe ser al menos 1.")

    n_mostrar = min(k, len(datos))
    indices = np.arange(n_mostrar)
    valores = datos[:n_mostrar]

    figura, eje = plt.subplots(figsize=(11, 4))
    eje.plot(indices, valores, color="#1f77b4", linewidth=0.9, alpha=0.85)
    eje.axhline(0.5, color="#d62728", linestyle="--", linewidth=1, alpha=0.6,
                label="Media teórica (0.5)")
    eje.set_xlabel("Índice")
    eje.set_ylabel("Valor generado")
    eje.set_ylim(-0.02, 1.02)
    eje.set_xlim(-1, n_mostrar)
    eje.set_title(titulo or f"Serie temporal — primeros {n_mostrar} números")
    eje.legend(loc="upper right", fontsize=9)
    eje.grid(alpha=0.25)

    figura.tight_layout()
    return figura
