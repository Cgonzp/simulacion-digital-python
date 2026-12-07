
"""Visualización de la distribución de números pseudoaleatorios."""

import matplotlib.pyplot as plt
import numpy as np


def graficar_distribucion(numeros, bins: int = 10):
    """Genera un histograma de la muestra y compara con U(0,1)."""

    datos = np.asarray(numeros, dtype=float)

    if datos.ndim != 1 or datos.size == 0:
        raise ValueError("La muestra debe ser un arreglo unidimensional no vacío.")

    if not np.all(np.isfinite(datos)):
        raise ValueError("La muestra contiene valores no finitos.")

    if np.any((datos < 0) | (datos >= 1)):
        raise ValueError("Los valores deben pertenecer al intervalo [0, 1).")

    if isinstance(bins, bool) or not isinstance(bins, int) or bins < 1:
        raise ValueError("bins debe ser un entero positivo.")

    figura, eje = plt.subplots(figsize=(9, 5))

    eje.hist(
        datos,
        bins=bins,
        range=(0, 1),
        density=True,
        edgecolor="black",
        alpha=0.7,
        label="Frecuencia relativa normalizada",
    )

    eje.axhline(
        y=1,
        linestyle="--",
        linewidth=2,
        label="Distribución uniforme teórica U(0,1)",
    )

    eje.set_title("Distribución de números pseudoaleatorios")
    eje.set_xlabel("Valor generado")
    eje.set_ylabel("Densidad")
    eje.set_xlim(0, 1)
    eje.legend()
    eje.grid(alpha=0.2)

    figura.tight_layout()

    return figura
