from __future__ import annotations

import math
from typing import Final

# Límite por defecto para `calcular_orden`. Evita cuelgues cuando `m` es enorme
# y `a` no es raíz primitiva. 10M iteraciones es ~1s en Python moderno.
MAX_ITER_ORDEN: Final[int] = 10_000_000


# --------------------------------------------------------------------------- #
# Divisibilidad y factorización
# --------------------------------------------------------------------------- #

def gcd(a: int, b: int) -> int:
    """Máximo común divisor (Euclides). Devuelve siempre no negativo."""
    return math.gcd(abs(a), abs(b))


def mcm(a: int, b: int) -> int:
    """
    Mínimo común múltiplo.

    Devuelve 0 si alguno de los argumentos es 0 (convención heredada del
    código original; ``math.lcm`` devolvería 0 también).

    Ejemplos:
        >>> mcm(4, 6)
        12
        >>> mcm(0, 5)
        0
    """
    if a == 0 or b == 0:
        return 0
    return abs(a * b) // gcd(a, b)


def factorizar(n: int) -> list[int]:
    """
    Devuelve la lista de factores primos de ``n`` con repetición (no única).

    Ejemplos:
        >>> factorizar(12)
        [2, 2, 3]
        >>> factorizar(1)
        [1]
        >>> factorizar(97)
        [97]

    Raises:
        ValueError: si ``n`` < 1.
    """
    if n < 1:
        raise ValueError(f"factorizar requiere n >= 1, recibido {n}")
    if n == 1:
        return [1]
    factores: list[int] = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            factores.append(d)
            n //= d
        d += 1 if d == 2 else 2  # 2, 3, 5, 7, 9... (salta pares)
    if n > 1:
        factores.append(n)
    return factores


def factores_unicos(n: int) -> list[int]:
    """Factores primos únicos de ``n``, ordenados ascendentemente."""
    return sorted(set(factorizar(n)))


# --------------------------------------------------------------------------- #
# Primalidad y función φ de Euler
# --------------------------------------------------------------------------- #

def es_primo(n: int) -> bool:
    """
    Test de primalidad por división hasta √n.

    Suficiente para los tamaños usados en este proyecto (m < 10^12 aprox.).
    Para números más grandes usar Miller-Rabin.

    Ejemplos:
        >>> es_primo(2), es_primo(17), es_primo(18)
        (True, True, False)
    """
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    for i in range(3, int(math.isqrt(n)) + 1, 2):
        if n % i == 0:
            return False
    return True


def euler_phi(n: int) -> int:
    """
    Función φ de Euler: cantidad de enteros en [1, n] coprimos con n.

    Ejemplos:
        >>> euler_phi(1), euler_phi(9), euler_phi(10)
        (1, 6, 4)

    Raises:
        ValueError: si ``n`` < 1.
    """
    if n < 1:
        raise ValueError(f"euler_phi requiere n >= 1, recibido {n}")
    if n == 1:
        return 1
    resultado = n
    p = 2
    while p * p <= n:
        if n % p == 0:
            while n % p == 0:
                n //= p
            resultado -= resultado // p
        p += 1
    if n > 1:
        resultado -= resultado // n
    return resultado


# --------------------------------------------------------------------------- #
# Orden multiplicativo y raíces primitivas
# --------------------------------------------------------------------------- #

def calcular_orden(a: int, m: int, max_iter: int = MAX_ITER_ORDEN) -> int:
    """
    Orden multiplicativo de ``a`` módulo ``m``: el menor ``k ≥ 1`` tal que
    ``a^k ≡ 1 (mod m)``.

    Devuelve ``0`` si:
      - ``a`` y ``m`` no son coprimos, o
      - el orden no se encontró en ``max_iter`` iteraciones.

    El límite ``max_iter`` es **crítico**: en el código original este método
    podía iterar hasta ``m`` veces (¡con m = 2^32 se colgaba!). El orden real
    siempre divide a φ(m), así que ``max_iter = φ(m)`` sería suficiente, pero
    como no queremos calcular φ(m) siempre, dejamos un tope configurable.

    Ejemplos:
        >>> calcular_orden(2, 7)   # 2^3 = 8 ≡ 1 mod 7
        3
        >>> calcular_orden(3, 7)   # 3^6 ≡ 1 mod 7
        6
        >>> calcular_orden(2, 4)   # gcd(2,4)=2 → no coprimos
        0
    """
    if m < 1:
        raise ValueError(f"m debe ser >= 1, recibido {m}")
    if gcd(a, m) != 1:
        return 0
    a_mod = a % m
    if a_mod == 1:
        return 1
    x = a_mod
    orden = 1
    while x != 1 and orden < max_iter:
        x = (x * a_mod) % m
        orden += 1
    return orden if x == 1 else 0


def es_raiz_primitiva(a: int, m: int) -> bool:
    """
    Verifica si ``a`` es raíz primitiva módulo ``m``.

    Condición: ``gcd(a, m) = 1`` y para todo factor primo ``p`` de φ(m),
    ``a^(φ(m)/p) mod m ≠ 1``.

    Ejemplos:
        >>> es_raiz_primitiva(3, 7)
        True
        >>> es_raiz_primitiva(2, 7)
        False
    """
    if m < 2:
        return False
    if gcd(a, m) != 1:
        return False
    phi = euler_phi(m)
    for p in factores_unicos(phi):
        if pow(a, phi // p, m) == 1:
            return False
    return True


# --------------------------------------------------------------------------- #
# Condiciones de período (Hull–Dobell y derivadas)
# --------------------------------------------------------------------------- #

def cumple_hull_dobell(a: int, c: int, m: int) -> tuple[bool, list[str]]:
    """
    Verifica las tres condiciones de **Hull–Dobell** para que un generador
    congruencial mixto ``X_{n+1} = (a·X_n + c) mod m`` tenga período completo
    (período = m) para cualquier semilla.

    Condiciones:
      1. ``gcd(c, m) == 1``
      2. ``a - 1`` es divisible por todos los factores primos de ``m``
      3. Si ``4 | m``, entonces ``4 | (a - 1)``

    Returns:
        (todas_se_cumplen, lista_de_mensajes_legibles)

    Ejemplos:
        >>> ok, msgs = cumple_hull_dobell(a=5, c=3, m=16)
        >>> ok
        True
        >>> ok2, _ = cumple_hull_dobell(a=4, c=3, m=16)
        >>> ok2
        False
    """
    mensajes: list[str] = []

    cond1 = gcd(c, m) == 1
    mensajes.append(f"gcd(c, m) = 1: {cond1}")

    cond2 = all((a - 1) % p == 0 for p in factores_unicos(m) if p != 1)
    mensajes.append(f"a-1 divisible por factores primos de m: {cond2}")

    cond3 = True
    if m % 4 == 0:
        cond3 = (a - 1) % 4 == 0
        mensajes.append(f"Si 4|m entonces 4|(a-1): {cond3}")

    return (cond1 and cond2 and cond3), mensajes


def es_potencia_de_dos(m: int) -> bool:
    """``True`` si ``m`` es potencia de 2 (incluye m=1)."""
    return m > 0 and (m & (m - 1)) == 0


# --------------------------------------------------------------------------- #
# Simulación de período (solo para m pequeños — bloqueante!)
# --------------------------------------------------------------------------- #

def simular_periodo_mixto(
    a: int,
    c: int,
    m: int,
    semilla: int,
    max_iter: int | None = None,
) -> int:
    """
    Encuentra el período real de un generador mixto **simulando** hasta
    detectar la primera repetición (ciclo de Floyd conceptual, aquí con dict).

    ⚠️ Solo apto para ``m`` pequeños (recomendado ``m ≤ 10^6``). Para ``m``
    grandes usar las condiciones de Hull–Dobell y estimaciones.

    Args:
        max_iter: tope de iteraciones. Por defecto ``m``.

    Returns:
        Longitud del ciclo. Si no se detecta repetición en ``max_iter``,
        devuelve ``max_iter``.
    """
    if m < 1:
        raise ValueError(f"m debe ser >= 1, recibido {m}")
    if max_iter is None:
        max_iter = m

    visitados: dict[int, int] = {}
    x = semilla % m
    for i in range(max_iter):
        if x in visitados:
            return i - visitados[x]
        visitados[x] = i
        x = (a * x + c) % m
    return max_iter

# --------------------------------------------------------------------------- #
# Helpers usados por generadores
# --------------------------------------------------------------------------- #

def factores_primos_distintos(n: int) -> set[int]:
    """
    Factores primos distintos de ``n`` como conjunto.

    Alias semántico de ``set(factores_unicos(n))`` pero mantiene la API que
    usaban los generadores originales.

    Ejemplos:
        >>> factores_primos_distintos(12)
        {2, 3}
        >>> factores_primos_distintos(97)
        {97}

    Raises:
        ValueError: si ``n`` < 2.
    """
    if n < 2:
        raise ValueError(f"factores_primos_distintos requiere n >= 2, recibido {n}")
    return set(factores_unicos(n))


def son_coprimos(a: int, b: int) -> bool:
    """``True`` si ``gcd(a, b) == 1``."""
    return gcd(a, b) == 1
