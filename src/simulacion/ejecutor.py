"""
Orquestación del pipeline: generar → validar → pruebas → resumen.

Funciones públicas (granulares):
  - ``generar_y_validar``: solo generar + diagnóstico de calidad.
  - ``correr_pruebas``: solo correr las pruebas seleccionadas sobre una muestra.
  - ``construir_resumen``: solo agregar resultados en un ``ResumenPruebas``.
  - ``ejecutar_simulacion``: pipeline completo (las tres anteriores).

Ninguna función depende de Streamlit.
"""

from __future__ import annotations

from collections.abc import Callable

from src.estadistica import (
    ResultadoPrueba,
    ResumenPruebas,
    prueba_frecuencia,
    prueba_kolmogorov_smirnov,
    prueba_poker,
    prueba_promedios,
    prueba_series,
    verificar_calidad_muestra,
)
from src.generadores.base import GeneradorBase

from .base import ConfiguracionPruebas, ReporteCompleto

# --------------------------------------------------------------------------- #
# Registro de pruebas: nombre → función que ejecuta
# --------------------------------------------------------------------------- #

def _registro_pruebas(
    numeros: list[float],
    config: ConfiguracionPruebas,
) -> dict[str, Callable[[], ResultadoPrueba]]:
    """
    Devuelve un dict ``nombre → función que ejecuta la prueba``.

    Se construye con closures para capturar ``numeros`` y ``config`` sin
    repetir argumentos en cada rama.
    """
    return {
        "promedios": lambda: prueba_promedios(numeros, config.alpha),
        "frecuencia": lambda: prueba_frecuencia(
            numeros, config.k_frecuencia, config.alpha
        ),
        "series": lambda: prueba_series(numeros, config.k_series, config.alpha),
        "kolmogorov_smirnov": lambda: prueba_kolmogorov_smirnov(numeros, config.alpha),
        "poker": lambda: prueba_poker(numeros, config.digitos_poker, config.alpha),
    }


# --------------------------------------------------------------------------- #
# API granular
# --------------------------------------------------------------------------- #

def generar_y_validar(
    generador: GeneradorBase,
    n: int,
    config: ConfiguracionPruebas | None = None,
) -> ReporteCompleto:
    if config is None:
        config = ConfiguracionPruebas()

    numeros, info = generador.generar(n)

    periodo = config.periodo_max
    if periodo == 0:
        # 1. Intento directo: el generador rellena info.periodo en generar().
        if info.periodo is not None:
            periodo = info.periodo
        # 2. Fallback: buscar período en info.extra (varias estructuras posibles).
        elif isinstance(info.extra, dict):
            # 2a. Clave directa "periodo_maximo".
            if "periodo_maximo" in info.extra:
                periodo = int(info.extra["periodo_maximo"] or 0)
            # 2b. Anidada en "hull_dobell" (generador mixto).
            elif isinstance(info.extra.get("hull_dobell"), dict):
                periodo = int(
                    info.extra["hull_dobell"].get("periodo_maximo") or 0
                )
            # 2c. Anidada en "condiciones_periodo" (generador multiplicativo).
            elif isinstance(info.extra.get("condiciones_periodo"), dict):
                periodo = int(
                    info.extra["condiciones_periodo"].get("periodo_maximo_teorico") or 0
                )
        # 3. Sin período conocido.
        else:
            periodo = 0

    calidad = verificar_calidad_muestra(numeros, n, periodo)

    reporte = ReporteCompleto(
        numeros=numeros,
        info_generacion=info,
        calidad=calidad,
        configuracion=config,
    )

    for adv in info.advertencias:
        reporte.agregar_advertencia(adv)
    for adv in calidad.get("advertencias", []):
        reporte.agregar_advertencia(adv)

    return reporte


def correr_pruebas(
    numeros: list[float],
    config: ConfiguracionPruebas,
) -> tuple[dict[str, ResultadoPrueba], dict[str, str]]:
    """
    Corre las pruebas seleccionadas en ``config.pruebas`` sobre ``numeros``.

    Si una prueba lanza ``ValueError`` (típicamente por muestra insuficiente),
    se **omite** y su razón se registra en el segundo valor de retorno.
    Otras excepciones (``TypeError``, bugs) se propagan.

    Args:
        numeros: muestra a analizar.
        config: configuración con las pruebas a ejecutar.

    Returns:
        ``(resultados, pruebas_omitidas)``:
          - ``resultados``: nombre → ``ResultadoPrueba`` de las pruebas que
            corrieron con éxito.
          - ``pruebas_omitidas``: nombre → razón de omisión.
    """
    resultados: dict[str, ResultadoPrueba] = {}
    pruebas_omitidas: dict[str, str] = {}

    registro = _registro_pruebas(numeros, config)

    for nombre in config.pruebas:
        if nombre not in registro:
            pruebas_omitidas[nombre] = "prueba no registrada"
            continue
        try:
            resultados[nombre] = registro[nombre]()
        except ValueError as exc:
            pruebas_omitidas[nombre] = str(exc)

    return resultados, pruebas_omitidas


def construir_resumen(
    resultados: dict[str, ResultadoPrueba],
    pruebas_omitidas: dict[str, str] | None = None,
) -> ResumenPruebas:
    """
    Construye un ``ResumenPruebas`` a partir de los resultados.

    Las pruebas omitidas **no** cuentan en el resumen (no son ni PASA ni FALLA).
    """
    resumen = ResumenPruebas()
    for resultado in resultados.values():
        resumen.agregar(resultado)
    return resumen


def ejecutar_simulacion(
    generador: GeneradorBase,
    n: int,
    config: ConfiguracionPruebas | None = None,
) -> ReporteCompleto:
    """
    Pipeline completo: generar + validar + correr pruebas + resumen.

    Args:
        generador: instancia de cualquier ``GeneradorBase``.
        n: cantidad de números a generar.
        config: configuración (default: ``ConfiguracionPruebas()``).

    Returns:
        ``ReporteCompleto`` con todos los campos poblados.

    Ejemplo:
        >>> from src.generadores import GeneradorCongruencialMixto
        >>> g = GeneradorCongruencialMixto(1, 5, 3, 16)
        >>> reporte = ejecutar_simulacion(g, 100)
        >>> reporte.resumen.total  # 5 pruebas, o menos si se omitieron
        5
    """
    if config is None:
        config = ConfiguracionPruebas()

    # 1. Generar + validar
    reporte = generar_y_validar(generador, n, config)

    # 2. Correr pruebas
    resultados, omitidas = correr_pruebas(reporte.numeros, config)
    reporte.resultados = resultados
    reporte.pruebas_omitidas = omitidas

    # 3. Consolidar advertencias de las pruebas
    for resultado in resultados.values():
        for adv in resultado.advertencias:
            reporte.agregar_advertencia(f"[{resultado.nombre}] {adv}")

    # 4. Resumen
    reporte.resumen = construir_resumen(resultados, omitidas)

    return reporte
