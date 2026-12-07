
"""Visualización de frecuencias observadas y esperadas."""

import matplotlib.pyplot as plt
import numpy as np


def graficar_frecuencias(numeros, k: int = 10):
    """Compara las frecuencias observadas y esperadas por intervalo."""

    datos = np.asarray(numeros, dtype=float)

    if datos.ndim != 1 or datos.size == 0:
        raise ValueError("La muestra debe ser un arreglo unidimensional no vacío.")

    if not np.all(np.isfinite(datos)):
        raise ValueError("La muestra contiene valores no finitos.")

    if np.any((datos < 0) | (datos >= 1)):
        raise ValueError("Los valores deben pertenecer al intervalo [0, 1).")

    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError("k debe ser un entero positivo.")

    observadas, bordes = np.histogram(
        datos,
        bins=k,
        range=(0, 1),
    )

    esperada = len(datos) / k

    posiciones = np.arange(k)
    ancho = 0.4

    figura, eje = plt.subplots(figsize=(10, 5))

    eje.bar(
        posiciones - ancho / 2,
        observadas,
        width=ancho,
        label="Frecuencias observadas",
    )

    eje.bar(
        posiciones + ancho / 2,
        np.full(k, esperada),
        width=ancho,
        label="Frecuencias esperadas",
    )

    etiquetas = [
        f"{bordes[i]:.1f}-{bordes[i + 1]:.1f}"
        for i in range(k)
    ]

    eje.set_xticks(posiciones)
    eje.set_xticklabels(etiquetas)

    eje.set_title("Frecuencias observadas vs. esperadas")
    eje.set_xlabel("Intervalos")
    eje.set_ylabel("Cantidad de valores")
    eje.legend()
    eje.grid(axis="y", alpha=0.2)

    figura.tight_layout()

    return figura
