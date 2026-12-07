import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
import streamlit as st
import time
from io import StringIO
import math
from math import gcd
import sympy as sp
from typing import Dict, List, Tuple, Union
import random

class GeneradoresAleatorios:
    def __init__(self):
        self.historial_parametros = {}
    
    def calcular_periodo_real(self, metodo: str, **params) -> Tuple[int, List[str], str]:
        """Calcula el período REAL considerando las condiciones matemáticas"""
        if metodo == "Mixto":
            return self._periodo_mixto(**params)
        elif metodo == "Multiplicativo":
            return self._periodo_multiplicativo(**params)
        elif metodo == "Aditivo":
            return self._periodo_aditivo(**params)
        elif metodo == "Fibonacci Retrasado":
            return self._periodo_fibonacci(**params)
        elif metodo == "Compuesto":
            return self._periodo_compuesto(**params)
        return params.get('m', 2**32) // 4, ["Método no reconocido"], "ESTIMADO"
    
    def _periodo_mixto(self, a: int, c: int, m: int, semilla: int = 1) -> Tuple[int, List[str], str]:
        """Calcula el período REAL para generador mixto"""
        condiciones = []
        
        # Condición 1: gcd(c, m) = 1
        cond1 = gcd(c, m) == 1
        condiciones.append(f"gcd(c, m) = 1: {cond1}")
        
        # Condición 2: a-1 divisible por todos los factores primos de m
        factores_primos = self._factorizar(m)
        cond2 = all((a - 1) % p == 0 for p in set(factores_primos))
        condiciones.append(f"a-1 divisible por factores primos de m: {cond2}")
        
        # Condición 3: Si m es divisible por 4, a-1 también
        cond3 = True
        if m % 4 == 0:
            cond3 = (a - 1) % 4 == 0
            condiciones.append(f"Si 4|m entonces 4|(a-1): {cond3}")
        
        # Si se cumplen todas las condiciones, período = m
        if cond1 and cond2 and cond3:
            return m, condiciones, "COMPLETO"
        
        # Si no, calcular período real mediante simulación (para m pequeños)
        if m <= 1000000:  # Solo para m manejables
            periodo_real = self._simular_periodo_mixto(a, c, m, semilla)
            return periodo_real, condiciones, "PARCIAL"
        
        # Para m grandes, estimación conservadora
        if cond1 and cond2:  # Si falla solo cond3
            periodo_estimado = m // 4
        elif cond1:  # Si falla cond2 y cond3
            periodo_estimado = m // 4
        else:
            periodo_estimado = m // 16  # Muy conservador
        
        return periodo_estimado, condiciones, "ESTIMADO"
    
    def _periodo_multiplicativo(self, a: int, m: int, semilla: int = 1) -> Tuple[int, List[str], str]:
        """Calcula el período REAL para generador multiplicativo"""
        condiciones = []
        
        # Para m potencia de 2
        if m & (m - 1) == 0:  # m es potencia de 2
            k = int(math.log2(m))
            if k >= 3:
                # Condición: a ≡ 3 u 5 mod 8 para máximo período
                cond_a = (a % 8 == 3 or a % 8 == 5)
                condiciones.append(f"a ≡ 3 u 5 mod 8: {cond_a}")
                
                if cond_a:
                    periodo_max = 2**(k-2)
                    condiciones.append("Período máximo alcanzable")
                    return periodo_max, condiciones, "MÁXIMO"
                else:
                    periodo_estimado = 2**(k-3) if k >= 4 else m // 8
                    return periodo_estimado, condiciones, "REDUCIDO"
            else:
                return m // 4, ["m demasiado pequeño para período largo"], "LIMITADO"
        
        # Para m primo
        if self._es_primo(m):
            # Período máximo = m-1 si a es raíz primitiva
            if self._es_raiz_primitiva(a, m):
                condiciones.append("a es raíz primitiva módulo m primo")
                return m - 1, condiciones, "MÁXIMO"
            else:
                orden = self._calcular_orden(a, m)
                condiciones.append(f"Orden de a módulo m: {orden}")
                return orden, condiciones, "REAL"
        
        # Para m compuesto general
        phi_m = self._euler_phi(m)
        orden = self._calcular_orden(a, m) if m < 1000000 else phi_m // 2
        condiciones.append(f"φ(m) = {phi_m}, orden estimado: {orden}")
        return orden, condiciones, "ESTIMADO"
    
    def _periodo_aditivo(self, k: int, m: int, semillas: List[int]) -> Tuple[int, List[str], str]:
        """Calcula el período estimado para generador aditivo"""
        # El período máximo teórico es m * (2^k - 1) en condiciones ideales
        periodo_teorico = m * (2**k - 1)
        
        # En la práctica, depende de las semillas iniciales
        condiciones = [
            f"k (retardo) = {k}",
            f"m = {m}",
            f"Período teórico máximo: {periodo_teorico:,}"
        ]
        
        # Estimación práctica (conservadora)
        periodo_practico = min(periodo_teorico, m * k * 10)
        condiciones.append(f"Período práctico estimado: {periodo_practico:,}")
        
        return periodo_practico, condiciones, "ESTIMADO"
    
    def _periodo_fibonacci(self, k: int, m: int, operacion: str, semillas: List[int]) -> Tuple[int, List[str], str]:
        """Calcula el período estimado para generador Fibonacci"""
        # Similar al aditivo pero depende de la operación
        if operacion == 'multiplicacion':
            base_periodo = m // 4
        else:
            base_periodo = m
        
        periodo_teorico = base_periodo * (2**k - 1)
        condiciones = [
            f"k (retardo) = {k}",
            f"m = {m}",
            f"Operación: {operacion}",
            f"Período teórico máximo: {periodo_teorico:,}"
        ]
        
        periodo_practico = min(periodo_teorico, m * k * 8)
        return periodo_practico, condiciones, "ESTIMADO"
    
    def _periodo_compuesto(self, m1: int, m2: int, a1: int, a2: int) -> Tuple[int, List[str], str]:
        """Calcula el período estimado para generador compuesto"""
        # Período es aproximadamente el mcm de los períodos individuales
        periodo1, cond1, _ = self._periodo_multiplicativo(a1, m1)
        periodo2, cond2, _ = self._periodo_multiplicativo(a2, m2)
        
        periodo_compuesto = self._mcm(periodo1, periodo2)
        
        condiciones = [
            f"Generador 1: período ≈ {periodo1:,}",
            f"Generador 2: período ≈ {periodo2:,}",
            f"Período compuesto (mcm): {periodo_compuesto:,}"
        ]
        
        return periodo_compuesto, condiciones, "COMPUESTO"
    
    def _factorizar(self, n: int) -> List[int]:
        """Factoriza un número en sus factores primos"""
        if n == 1:
            return [1]
        factores = []
        d = 2
        while d * d <= n:
            while n % d == 0:
                factores.append(d)
                n //= d
            d += 1
        if n > 1:
            factores.append(n)
        return factores
    
    def _es_primo(self, n: int) -> bool:
        """Verifica si un número es primo"""
        if n < 2:
            return False
        if n == 2:
            return True
        if n % 2 == 0:
            return False
        for i in range(3, int(math.sqrt(n)) + 1, 2):
            if n % i == 0:
                return False
        return True
    
    def _euler_phi(self, n: int) -> int:
        """Calcula la función φ de Euler"""
        if n < 1:
            return 0
        if n == 1:
            return 1
        result = n
        p = 2
        while p * p <= n:
            if n % p == 0:
                while n % p == 0:
                    n //= p
                result -= result // p
            p += 1
        if n > 1:
            result -= result // n
        return result
    
    def _es_raiz_primitiva(self, a: int, m: int) -> bool:
        """Verifica si a es raíz primitiva módulo m"""
        if gcd(a, m) != 1:
            return False
        
        phi_m = self._euler_phi(m)
        factores_phi = set(self._factorizar(phi_m))
        
        for p in factores_phi:
            if pow(a, phi_m // p, m) == 1:
                return False
        return True
    
    def _calcular_orden(self, a: int, m: int) -> int:
        """Calcula el orden de a módulo m (para m pequeños)"""
        if gcd(a, m) != 1:
            return 0
        
        x = a % m
        orden = 1
        while x != 1 and orden <= m:
            x = (x * a) % m
            orden += 1
        return orden if orden <= m else 0
    
    def _simular_periodo_mixto(self, a: int, c: int, m: int, semilla: int) -> int:
        """Simula el generador para encontrar el período real"""
        visitados = {}
        x = semilla
        iteracion = 0
        
        while x not in visitados and iteracion <= m:
            visitados[x] = iteracion
            x = (a * x + c) % m
            iteracion += 1
        
        if iteracion > m:
            return m  # No se encontró repetición, asumir período máximo
        
        return iteracion - visitados[x]
    
    def _mcm(self, a: int, b: int) -> int:
        """Calcula el mínimo común múltiplo"""
        return abs(a * b) // gcd(a, b) if a and b else 0
    
    def mixto(self, semilla: int, a: int, c: int, m: int, n: int) -> Tuple[List[float], Dict]:
        """Generador congruencial mixto con validación completa"""
        # Calcular período real
        periodo_real, condiciones, tipo_periodo = self.calcular_periodo_real(
            "Mixto", a=a, c=c, m=m, semilla=semilla
        )
        
        # Validar parámetros
        problemas = []
        if gcd(c, m) != 1:
            problemas.append("c y m no son primos relativos")
        
        factores_m = set(self._factorizar(m))
        for p in factores_m:
            if p != 1 and (a - 1) % p != 0:
                problemas.append(f"a-1 no divisible por factor primo {p}")
        
        if m % 4 == 0 and (a - 1) % 4 != 0:
            problemas.append("m divisible por 4 pero a-1 no")
        
        # Ajustar n al período real
        n_efectivo = min(n, periodo_real)
        
        # Generar números
        numeros = []
        x = semilla
        
        for i in range(n_efectivo):
            x = (a * x + c) % m
            numeros.append(x / m)
        
        info_generacion = {
            'n_solicitado': n,
            'n_generado': n_efectivo,
            'periodo_real': periodo_real,
            'tipo_periodo': tipo_periodo,
            'problemas_parametros': problemas,
            'condiciones_periodo': condiciones,
            'advertencias': []
        }
        
        if problemas:
            info_generacion['advertencias'].extend(problemas)
        
        if n_efectivo < n:
            info_generacion['advertencias'].append(
                f"n reducido de {n} a {n_efectivo} por límite de período"
            )
        
        return numeros, info_generacion
    
    def multiplicativo(self, semilla: int, a: int, m: int, n: int) -> Tuple[List[float], Dict]:
        """Generador congruencial multiplicativo con validación"""
        # Asegurar semilla impar
        if semilla % 2 == 0:
            semilla += 1
        
        # Calcular período real
        periodo_real, condiciones, tipo_periodo = self.calcular_periodo_real(
            "Multiplicativo", a=a, m=m, semilla=semilla
        )
        
        # Validar parámetros
        problemas = []
        if m % 2 == 0 and not (a % 8 == 3 or a % 8 == 5):
            problemas.append("Para m potencia de 2, a debería ser ≡ 3 u 5 mod 8")
        
        if gcd(a, m) != 1:
            problemas.append("a y m no son primos relativos")
        
        # Ajustar n al período real
        n_efectivo = min(n, periodo_real)
        
        # Generar números
        numeros = []
        x = semilla
        
        for i in range(n_efectivo):
            x = (a * x) % m
            numeros.append(x / m)
        
        info_generacion = {
            'n_solicitado': n,
            'n_generado': n_efectivo,
            'periodo_real': periodo_real,
            'tipo_periodo': tipo_periodo,
            'problemas_parametros': problemas,
            'condiciones_periodo': condiciones,
            'advertencias': []
        }
        
        if problemas:
            info_generacion['advertencias'].extend(problemas)
        
        if n_efectivo < n:
            info_generacion['advertencias'].append(
                f"n reducido de {n} a {n_efectivo} por límite de período"
            )
        
        return numeros, info_generacion
    
    def aditivo(self, semillas: List[int], m: int, n: int) -> Tuple[List[float], Dict]:
        """Generador congruencial aditivo corregido"""
        k = len(semillas)
        
        # Calcular período estimado
        periodo_real, condiciones, tipo_periodo = self.calcular_periodo_real(
            "Aditivo", k=k, m=m, semillas=semillas
        )
        
        # Ajustar n al período real
        n_efectivo = min(n, periodo_real)
        
        valores = semillas.copy()
        numeros = []
        
        # Asegurar que tenemos suficientes valores iniciales
        while len(valores) < k + n_efectivo:
            nuevo_valor = (valores[-1] + valores[-k]) % m
            valores.append(nuevo_valor)
        
        # Tomar los últimos n valores
        numeros = [x / m for x in valores[k:k+n_efectivo]]
        
        info_generacion = {
            'n_solicitado': n,
            'n_generado': n_efectivo,
            'periodo_real': periodo_real,
            'tipo_periodo': tipo_periodo,
            'condiciones_periodo': condiciones,
            'advertencias': []
        }
        
        if n_efectivo < n:
            info_generacion['advertencias'].append(
                f"n reducido de {n} a {n_efectivo} por límite de período estimado"
            )
        
        return numeros, info_generacion
    
    def fibonacci_retrasado(self, semillas: List[int], m: int, n: int, operacion: str = 'suma') -> Tuple[List[float], Dict]:
        """Generador Fibonacci retrasado corregido"""
        k = len(semillas)
        
        # Calcular período estimado
        periodo_real, condiciones, tipo_periodo = self.calcular_periodo_real(
            "Fibonacci Retrasado", k=k, m=m, operacion=operacion, semillas=semillas
        )
        
        # Ajustar n al período real
        n_efectivo = min(n, periodo_real)
        
        valores = semillas.copy()
        numeros = []
        
        while len(valores) < k + n_efectivo:
            if operacion == 'suma':
                nuevo_valor = (valores[-1] + valores[-k]) % m
            elif operacion == 'resta':
                nuevo_valor = (valores[-1] - valores[-k]) % m
            elif operacion == 'multiplicacion':
                nuevo_valor = (valores[-1] * valores[-k]) % m
            else:
                nuevo_valor = (valores[-1] + valores[-k]) % m
            valores.append(nuevo_valor)
        
        numeros = [x / m for x in valores[k:k+n_efectivo]]
        
        info_generacion = {
            'n_solicitado': n,
            'n_generado': n_efectivo,
            'periodo_real': periodo_real,
            'tipo_periodo': tipo_periodo,
            'condiciones_periodo': condiciones,
            'advertencias': []
        }
        
        if n_efectivo < n:
            info_generacion['advertencias'].append(
                f"n reducido de {n} a {n_efectivo} por límite de período estimado"
            )
        
        return numeros, info_generacion
    
    def compuesto(self, semilla1: int, semilla2: int, m1: int, m2: int, n: int) -> Tuple[List[float], Dict]:
        """Generador compuesto mejorado"""
        a1, a2 = 1664525, 22695477
        
        # Calcular período estimado
        periodo_real, condiciones, tipo_periodo = self.calcular_periodo_real(
            "Compuesto", m1=m1, m2=m2, a1=a1, a2=a2
        )
        
        # Ajustar n al período real
        n_efectivo = min(n, periodo_real)
        
        x, y = semilla1, semilla2
        numeros = []
        
        for _ in range(n_efectivo):
            x = (a1 * x) % m1
            y = (a2 * y) % m2
            z = (x + y) % min(m1, m2)
            numeros.append(z / min(m1, m2))
        
        info_generacion = {
            'n_solicitado': n,
            'n_generado': n_efectivo,
            'periodo_real': periodo_real,
            'tipo_periodo': tipo_periodo,
            'condiciones_periodo': condiciones,
            'advertencias': []
        }
        
        if n_efectivo < n:
            info_generacion['advertencias'].append(
                f"n reducido de {n} a {n_efectivo} por límite de período estimado"
            )
        
        return numeros, info_generacion

class PruebasEstadisticas:
    def __init__(self):
        self.alpha = 0.05  # Nivel de significancia
    
    def verificar_calidad_muestra(self, numeros: List[float], n_solicitado: int, periodo_max: int) -> Dict:
        """Verifica si la muestra es de calidad suficiente para las pruebas"""
        n_real = len(numeros)
        
        resultados = {
            'n_solicitado': n_solicitado,
            'n_generado': n_real,
            'periodo_max': periodo_max,
            'ratio_periodo': n_real / periodo_max if periodo_max > 0 else 1.0,
            'advertencias': []
        }
        
        if n_real < n_solicitado:
            resultados['advertencias'].append(f"Se generaron {n_real} números de {n_solicitado} solicitados")
        
        if periodo_max > 0 and n_real > periodo_max * 0.9:
            resultados['advertencias'].append("Muestra muy cercana al período máximo (≥90%)")
        
        if periodo_max > 0 and n_real > periodo_max:
            resultados['advertencias'].append("❌ Muestra mayor que el período máximo (repeticiones seguras)")
        
        if n_real < 1000:
            resultados['advertencias'].append("Muestra pequeña (<1000), pruebas pueden ser menos confiables")
        
        # Calcular calidad general
        if not resultados['advertencias']:
            resultados['calidad'] = "ALTA"
        elif len(resultados['advertencias']) == 1:
            resultados['calidad'] = "MEDIA"
        else:
            resultados['calidad'] = "BAJA"
        
        return resultados
    
    def prueba_promedios(self, numeros: List[float]) -> Dict:
        """Prueba de promedios: verifica si la media es aproximadamente 0.5"""
        media = np.mean(numeros)
        n = len(numeros)
        varianza_teorica = 1/12
        
        # Estadístico Z
        estadistico = (media - 0.5) * np.sqrt(n) / np.sqrt(varianza_teorica)
        p_valor = 2 * (1 - stats.norm.cdf(abs(estadistico)))
        
        # Test de hipótesis
        z_critico = stats.norm.ppf(1 - self.alpha/2)
        intervalo_confianza = (
            0.5 - z_critico/np.sqrt(12*n), 
            0.5 + z_critico/np.sqrt(12*n)
        )
        
        # Decisión basada en intervalo de confianza
        pasa_prueba = intervalo_confianza[0] <= media <= intervalo_confianza[1]
        
        return {
            'estadistico': estadistico,
            'p_valor': p_valor,
            'media': media,
            'intervalo_confianza': intervalo_confianza,
            'resultado': "PASA" if pasa_prueba else "FALLA",
            'interpretacion': f"Media dentro del intervalo de confianza al {(1-self.alpha)*100}%"
        }
    
    def prueba_frecuencia(self, numeros: List[float], intervalos: int = 10) -> Dict:
        """Prueba de frecuencia (chi-cuadrado)"""
        frec_obs, bins = np.histogram(numeros, bins=intervalos, range=(0, 1))
        frec_esp = len(numeros) / intervalos
        
        # Calcular chi-cuadrado
        chi2 = np.sum((frec_obs - frec_esp)**2 / frec_esp)
        grados_libertad = intervalos - 1
        p_valor = 1 - stats.chi2.cdf(chi2, grados_libertad)
        
        # Test de hipótesis
        chi2_critico = stats.chi2.ppf(1 - self.alpha, grados_libertad)
        pasa_prueba = chi2 <= chi2_critico
        
        return {
            'estadistico': chi2,
            'p_valor': p_valor,
            'grados_libertad': grados_libertad,
            'chi2_critico': chi2_critico,
            'frecuencias_observadas': frec_obs,
            'frecuencia_esperada': frec_esp,
            'resultado': "PASA" if pasa_prueba else "FALLA",
            'interpretacion': f"Distribución uniforme en {intervalos} intervalos"
        }
    
    def prueba_series(self, numeros: List[float], intervalos: int = 10) -> Dict:
        """Prueba de series: verifica correlación entre números consecutivos"""
        n = len(numeros)
        frec_obs = np.zeros((intervalos, intervalos))
        
        # Contar frecuencias de pares (i, i+1)
        for i in range(n - 1):
            idx1 = min(int(numeros[i] * intervalos), intervalos - 1)
            idx2 = min(int(numeros[i + 1] * intervalos), intervalos - 1)
            frec_obs[idx1, idx2] += 1
        
        # Frecuencia esperada corregida
        frec_esp = (n - 1) / (intervalos ** 2)
        chi2 = np.sum((frec_obs - frec_esp)**2 / frec_esp)
        grados_libertad = (intervalos ** 2) - 1
        p_valor = 1 - stats.chi2.cdf(chi2, grados_libertad)
        
        # Test de hipótesis
        chi2_critico = stats.chi2.ppf(1 - self.alpha, grados_libertad)
        pasa_prueba = chi2 <= chi2_critico
        
        return {
            'estadistico': chi2,
            'p_valor': p_valor,
            'grados_libertad': grados_libertad,
            'chi2_critico': chi2_critico,
            'matriz_frecuencias': frec_obs,
            'resultado': "PASA" if pasa_prueba else "FALLA",
            'interpretacion': f"Independencia entre números consecutivos en {intervalos}x{intervalos} intervalos"
        }
    
    def prueba_kolmogorov_smirnov(self, numeros: List[float]) -> Dict:
        """Prueba de Kolmogorov-Smirnov"""
        n = len(numeros)
        numeros_ordenados = np.sort(numeros)
        
        # Distribución acumulada empírica
        fn = np.arange(1, n + 1) / n
        
        # Estadístico D
        d_plus = np.max(np.abs(fn - numeros_ordenados))
        d_minus = np.max(np.abs(numeros_ordenados - (np.arange(0, n) / n)))
        d = max(d_plus, d_minus)
        
        # Valor crítico y p-valor
        d_critico = 1.36 / np.sqrt(n)  # Para alpha=0.05
        p_valor = stats.kstwobign.sf(d * np.sqrt(n))
        
        pasa_prueba = d <= d_critico
        
        return {
            'estadistico': d,
            'p_valor': p_valor,
            'd_critico': d_critico,
            'n': n,
            'resultado': "PASA" if pasa_prueba else "FALLA",
            'interpretacion': "Bondad de ajuste a distribución uniforme"
        }
    
    def prueba_poker(self, numeros: List[float], digitos: int = 5) -> Dict:
        """Prueba del poker: analiza patrones en grupos de dígitos"""
        # Convertir números a cadenas de dígitos
        digitos_str = []
        for num in numeros:
            s = f"{num:.10f}".split('.')[1][:digitos]
            digitos_str.append(s)
        
        # Clasificar cada grupo de dígitos
        categorias = {
            'Todos diferentes': 0,
            'Un par': 0,
            'Dos pares': 0,
            'Tercia': 0,
            'Tercia y par': 0,
            'Póker': 0,
            'Todos iguales': 0
        }
        
        for d_str in digitos_str:
            conteo = {}
            for digito in d_str:
                conteo[digito] = conteo.get(digito, 0) + 1
            
            valores = sorted(conteo.values(), reverse=True)
            
            if valores[0] == 5:
                categorias['Todos iguales'] += 1
            elif valores[0] == 4:
                categorias['Póker'] += 1
            elif valores[0] == 3 and len(valores) > 1 and valores[1] == 2:
                categorias['Tercia y par'] += 1
            elif valores[0] == 3:
                categorias['Tercia'] += 1
            elif valores[0] == 2 and len(valores) > 1 and valores[1] == 2:
                categorias['Dos pares'] += 1
            elif valores[0] == 2:
                categorias['Un par'] += 1
            else:
                categorias['Todos diferentes'] += 1
        
        # Probabilidades teóricas para 5 dígitos
        probabilidades = {
            'Todos diferentes': 0.3024,
            'Un par': 0.5040,
            'Dos pares': 0.1080,
            'Tercia': 0.0720,
            'Tercia y par': 0.0090,
            'Póker': 0.0045,
            'Todos iguales': 0.0001
        }
        
        n = len(numeros)
        frec_esp = {cat: prob * n for cat, prob in probabilidades.items()}
        frec_obs = list(categorias.values())
        frec_esp_list = [frec_esp[cat] for cat in categorias.keys()]
        
        # Calcular chi-cuadrado (combinando categorías con frecuencia esperada < 5)
        chi2 = 0
        grados_libertad = 0
        
        for i in range(len(frec_obs)):
            if frec_esp_list[i] >= 5:  # Regla práctica para chi-cuadrado
                chi2 += (frec_obs[i] - frec_esp_list[i])**2 / frec_esp_list[i]
                grados_libertad += 1
        
        grados_libertad = max(1, grados_libertad - 1)  # Al menos 1 grado de libertad
        
        p_valor = 1 - stats.chi2.cdf(chi2, grados_libertad) if grados_libertad > 0 else 1.0
        chi2_critico = stats.chi2.ppf(1 - self.alpha, grados_libertad) if grados_libertad > 0 else 0
        
        pasa_prueba = chi2 <= chi2_critico if grados_libertad > 0 else True
        
        return {
            'estadistico': chi2,
            'p_valor': p_valor,
            'grados_libertad': grados_libertad,
            'chi2_critico': chi2_critico,
            'categorias': categorias,
            'probabilidades': probabilidades,
            'resultado': "PASA" if pasa_prueba else "FALLA",
            'interpretacion': f"Distribución de patrones en {digitos} dígitos"
        }

class SimulacionFutbol:
    def __init__(self):
        self.equipos = {
            'local': {'nombre': 'Equipo Local', 'goles': 0, 'remates': 0, 'posesiones': 0},
            'visitante': {'nombre': 'Equipo Visitante', 'goles': 0, 'remates': 0, 'posesiones': 0}
        }
        self.eventos = []
        self.minutos_con_gol = []
        self.posesion_actual = 'local'
        self.numeros_utilizados = []
    
    def configurar_equipos(self, nombre_local: str, prob_remate_local: int, prob_gol_local: int,
                          nombre_visitante: str, prob_remate_visitante: int, prob_gol_visitante: int):
        """Configura los equipos con sus probabilidades"""
        self.equipos['local']['nombre'] = nombre_local
        self.equipos['local']['prob_remate'] = prob_remate_local
        self.equipos['local']['prob_gol'] = prob_gol_local
        
        self.equipos['visitante']['nombre'] = nombre_visitante
        self.equipos['visitante']['prob_remate'] = prob_remate_visitante
        self.equipos['visitante']['prob_gol'] = prob_gol_visitante
    
    def simular_partido(self, numeros_aleatorios: List[float], total_minutos: int = 90) -> Dict:
        """Simula un partido de fútbol completo"""
        self._reiniciar_simulacion()
        
        # Verificar que hay suficientes números (2 por minuto)
        numeros_necesarios = total_minutos * 2
        if len(numeros_aleatorios) < numeros_necesarios:
            st.warning(f"Solo hay {len(numeros_aleatorios)} números. Simulando {len(numeros_aleatorios)//2} minutos.")
            total_minutos = len(numeros_aleatorios) // 2
        
        indice_numero = 0
        
        for minuto in range(1, total_minutos + 1):
            if indice_numero >= len(numeros_aleatorios) - 1:
                break  # No hay suficientes números
                
            # Simular el minuto
            evento = self._simular_minuto(minuto, numeros_aleatorios[indice_numero], numeros_aleatorios[indice_numero + 1])
            self.eventos.append(evento)
            self.numeros_utilizados.extend([numeros_aleatorios[indice_numero], numeros_aleatorios[indice_numero + 1]])
            
            # Alternar posesión para el próximo minuto
            self.posesion_actual = 'visitante' if self.posesion_actual == 'local' else 'local'
            indice_numero += 2
        
        return self._generar_reporte()
    
    def _simular_minuto(self, minuto: int, num_remate: float, num_gol: float) -> Dict:
        """Simula un minuto de partido"""
        equipo = self.equipos[self.posesion_actual]
        equipo['posesiones'] += 1
        
        # Convertir números a porcentajes (0-100)
        porc_remate = num_remate * 100
        porc_gol = num_gol * 100
        
        # Verificar si hay remate
        if porc_remate <= equipo['prob_remate']:
            equipo['remates'] += 1
            
            # Verificar si es gol
            if porc_gol <= equipo['prob_gol']:
                equipo['goles'] += 1
                self.minutos_con_gol.append(minuto)
                
                return {
                    'minuto': minuto,
                    'equipo': self.posesion_actual,
                    'tipo': 'gol',
                    'descripcion': f"⚽ ¡GOOL del {equipo['nombre']}!",
                    'num_remate': porc_remate,
                    'num_gol': porc_gol,
                    'marcador': f"{self.equipos['local']['goles']}-{self.equipos['visitante']['goles']}"
                }
            else:
                return {
                    'minuto': minuto,
                    'equipo': self.posesion_actual,
                    'tipo': 'remate_fallado',
                    'descripcion': f"🎯 Remate del {equipo['nombre']} salvado",
                    'num_remate': porc_remate,
                    'num_gol': porc_gol,
                    'marcador': f"{self.equipos['local']['goles']}-{self.equipos['visitante']['goles']}"
                }
        else:
            return {
                'minuto': minuto,
                'equipo': self.posesion_actual,
                'tipo': 'posesion',
                'descripcion': f"⚡ Posesión del {equipo['nombre']} sin remate",
                'num_remate': porc_remate,
                'num_gol': porc_gol,
                'marcador': f"{self.equipos['local']['goles']}-{self.equipos['visitante']['goles']}"
            }
    
    def _reiniciar_simulacion(self):
        """Reinicia la simulación para un nuevo partido"""
        for equipo in self.equipos.values():
            equipo['goles'] = 0
            equipo['remates'] = 0
            equipo['posesiones'] = 0
        self.eventos = []
        self.minutos_con_gol = []
        self.posesion_actual = 'local'
        self.numeros_utilizados = []
    
    def _generar_reporte(self) -> Dict:
        """Genera un reporte completo del partido"""
        goles_local = self.equipos['local']['goles']
        goles_visitante = self.equipos['visitante']['goles']
        
        if goles_local > goles_visitante:
            resultado = f"Victoria del {self.equipos['local']['nombre']}"
        elif goles_visitante > goles_local:
            resultado = f"Victoria del {self.equipos['visitante']['nombre']}"
        else:
            resultado = "Empate"
        
        return {
            'resultado_final': resultado,
            'marcador': f"{goles_local}-{goles_visitante}",
            'estadisticas': {
                'goles_local': goles_local,
                'goles_visitante': goles_visitante,
                'remates_local': self.equipos['local']['remates'],
                'remates_visitante': self.equipos['visitante']['remates'],
                'posesiones_local': self.equipos['local']['posesiones'],
                'posesiones_visitante': self.equipos['visitante']['posesiones'],
                'efectividad_local': (goles_local / self.equipos['local']['remates'] * 100) if self.equipos['local']['remates'] > 0 else 0,
                'efectividad_visitante': (goles_visitante / self.equipos['visitante']['remates'] * 100) if self.equipos['visitante']['remates'] > 0 else 0,
                'minutos_con_gol': self.minutos_con_gol
            },
            'eventos': self.eventos,
            'numeros_utilizados': self.numeros_utilizados,
            'equipos': {
                'local': self.equipos['local']['nombre'],
                'visitante': self.equipos['visitante']['nombre']
            }
        }

def main():
    st.set_page_config(page_title="Simulación Digital", layout="wide")
    st.title("🔢 Simulación Digital - Generadores y Pruebas Estadísticas")
    
    # Inicializar session_state
    if 'numeros' not in st.session_state:
        st.session_state.numeros = None
    if 'info_generacion' not in st.session_state:
        st.session_state.info_generacion = None
    if 'metodo_actual' not in st.session_state:
        st.session_state.metodo_actual = None
    if 'datos_cargados' not in st.session_state:
        st.session_state.datos_cargados = False
    if 'reporte_futbol' not in st.session_state:
        st.session_state.reporte_futbol = None
    
    # Inicializar clases
    generador = GeneradoresAleatorios()
    pruebas = PruebasEstadisticas()
    
    # Sidebar para configuración
    st.sidebar.header("⚙️ Configuración")
    
    # Selección de método
    metodo = st.sidebar.selectbox(
        "Método de generación:",
        ["Mixto", "Multiplicativo", "Aditivo", "Fibonacci Retrasado", "Compuesto"]
    )
    
    st.session_state.metodo_actual = metodo
    
    # Parámetros generales
    n = st.sidebar.number_input("Cantidad de números:", min_value=100, max_value=1000000, value=1000)
    semilla = st.sidebar.number_input("Semilla principal:", value=12345)
    
    # Parámetros específicos por método
    if metodo == "Mixto":
        st.sidebar.subheader("Parámetros Mixto")
        col1, col2, col3 = st.sidebar.columns(3)
        with col1:
            a = st.number_input("a", value=1664525, key="a_mixto")
        with col2:
            c = st.number_input("c", value=1013904223, key="c_mixto")
        with col3:
            m = st.number_input("m", value=2**32, key="m_mixto")
        
        # Calcular y mostrar información del período
        periodo_real, condiciones, tipo_periodo = generador.calcular_periodo_real(
            "Mixto", a=a, c=c, m=m, semilla=semilla
        )
        
    elif metodo == "Multiplicativo":
        st.sidebar.subheader("Parámetros Multiplicativo")
        col1, col2 = st.sidebar.columns(2)
        with col1:
            a = st.number_input("a", value=1664525, key="a_mult")
        with col2:
            m = st.number_input("m", value=2**32, key="m_mult")
        
        periodo_real, condiciones, tipo_periodo = generador.calcular_periodo_real(
            "Multiplicativo", a=a, m=m, semilla=semilla
        )
        
    elif metodo == "Aditivo":
        st.sidebar.subheader("Parámetros Aditivo")
        k = st.sidebar.number_input("Retardo (k):", min_value=2, max_value=100, value=5)
        m = st.sidebar.number_input("m", value=2**32, key="m_adit")
        
        # Generar k semillas
        semillas = [semilla]
        for i in range(1, k):
            semillas.append((semillas[i-1] * 16807 + 12345) % 2147483647)
        
        periodo_real, condiciones, tipo_periodo = generador.calcular_periodo_real(
            "Aditivo", k=k, m=m, semillas=semillas
        )
        
    elif metodo == "Fibonacci Retrasado":
        st.sidebar.subheader("Parámetros Fibonacci")
        k = st.sidebar.number_input("Retardo (k):", min_value=2, max_value=100, value=5, key="k_fib")
        m = st.sidebar.number_input("m", value=2**32, key="m_fib")
        operacion = st.sidebar.selectbox("Operación:", ["suma", "resta", "multiplicacion"], key="op_fib")
        
        # Generar k semillas
        semillas = [semilla]
        for i in range(1, k):
            semillas.append((semillas[i-1] * 16807 + 12345) % 2147483647)
        
        periodo_real, condiciones, tipo_periodo = generador.calcular_periodo_real(
            "Fibonacci Retrasado", k=k, m=m, operacion=operacion, semillas=semillas
        )
        
    elif metodo == "Compuesto":
        st.sidebar.subheader("Parámetros Compuesto")
        col1, col2 = st.sidebar.columns(2)
        with col1:
            semilla2 = st.number_input("Semilla secundaria:", value=67890, key="s2_comp")
            m1 = st.number_input("m1", value=2**32, key="m1_comp")
        with col2:
            m2 = st.number_input("m2", value=2**31-1, key="m2_comp")
        
        periodo_real, condiciones, tipo_periodo = generador.calcular_periodo_real(
            "Compuesto", m1=m1, m2=m2, a1=1664525, a2=22695477
        )
    
    # Mostrar información del período en el sidebar
    if metodo in ["Mixto", "Multiplicativo", "Aditivo", "Fibonacci Retrasado", "Compuesto"]:
        st.sidebar.markdown("---")
        st.sidebar.subheader("📊 Información del Período")
        st.sidebar.write(f"**Período estimado:** {periodo_real:,}")
        st.sidebar.write(f"**Tipo:** {tipo_periodo}")
        
        # Advertencia si n > período
        if n > periodo_real:
            st.sidebar.error(f"🚫 n ({n}) > período ({periodo_real})")
            st.sidebar.warning("Los números se repetirán, afectando las pruebas")
            
            if st.sidebar.button("🔧 Ajustar n automáticamente", key="ajuste_auto"):
                n = periodo_real
                st.sidebar.success(f"n ajustado a {periodo_real}")
        
        with st.sidebar.expander("🔍 Detalles del período"):
            for cond in condiciones:
                st.write(f"• {cond}")
    
    # Sección para importar/exportar datos
    st.sidebar.markdown("---")
    st.sidebar.header("📁 Importar/Exportar datos")
    uploaded_file = st.sidebar.file_uploader("Cargar números desde CSV", type=['csv'])
    
    if uploaded_file is not None:
        try:
            datos_cargados = pd.read_csv(uploaded_file)
            if 'numeros' in datos_cargados.columns:
                numeros = datos_cargados['numeros'].values
                st.session_state.numeros = numeros
                st.session_state.datos_cargados = True
                st.session_state.info_generacion = {
                    'n_solicitado': len(numeros),
                    'n_generado': len(numeros),
                    'periodo_real': len(numeros),
                    'tipo_periodo': "ARCHIVO",
                    'advertencias': ["Datos cargados desde archivo"]
                }
                st.sidebar.success(f"✅ Datos cargados: {len(numeros)} números")
            else:
                st.sidebar.error("❌ El CSV debe tener una columna llamada 'numeros'")
        except Exception as e:
            st.sidebar.error(f"❌ Error al cargar el archivo: {e}")
    
    # Botón de generación (solo si no hay archivo cargado)
    if uploaded_file is None:
        if st.sidebar.button("🎲 Generar números aleatorios", type="primary", use_container_width=True):
            with st.spinner("Generando números..."):
                try:
                    if metodo == "Mixto":
                        numeros, info_generacion = generador.mixto(semilla, a, c, m, n)
                    elif metodo == "Multiplicativo":
                        numeros, info_generacion = generador.multiplicativo(semilla, a, m, n)
                    elif metodo == "Aditivo":
                        numeros, info_generacion = generador.aditivo(semillas, m, n)
                    elif metodo == "Fibonacci Retrasado":
                        numeros, info_generacion = generador.fibonacci_retrasado(semillas, m, n, operacion)
                    elif metodo == "Compuesto":
                        numeros, info_generacion = generador.compuesto(semilla, semilla2, m1, m2, n)
                    
                    st.session_state.numeros = numeros
                    st.session_state.info_generacion = info_generacion
                    st.session_state.datos_cargados = False
                    
                    # Mostrar advertencias
                    if info_generacion['advertencias']:
                        for adv in info_generacion['advertencias']:
                            st.sidebar.warning(adv)
                    else:
                        st.sidebar.success("✅ Números generados exitosamente!")
                        
                except Exception as e:
                    st.sidebar.error(f"❌ Error al generar números: {e}")
    
    # Mostrar resultados si hay números generados
    if st.session_state.numeros is not None:
        numeros = st.session_state.numeros
        
        # Header informativo
        if st.session_state.datos_cargados:
            st.success(f"📊 Analizando {len(numeros)} números cargados desde archivo")
        else:
            st.success(f"🎯 {len(numeros)} números generados con método: {st.session_state.metodo_actual}")
        
        # Análisis de calidad del generador
        if st.session_state.info_generacion:
            info_gen = st.session_state.info_generacion
            
            st.subheader("🔬 Análisis de Calidad del Generador")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Números generados", f"{info_gen['n_generado']:,}")
            
            with col2:
                st.metric("Período real", f"{info_gen['periodo_real']:,}")
            
            with col3:
                eficiencia = (info_gen['n_generado'] / info_gen['n_solicitado']) * 100
                st.metric("Eficiencia", f"{eficiencia:.1f}%")
            
            with col4:
                calidad = "ALTA" if not info_gen['advertencias'] else "MEDIA" if len(info_gen['advertencias']) <= 2 else "BAJA"
                color = "normal" if calidad == "ALTA" else "off" if calidad == "MEDIA" else "inverse"
                st.metric("Calidad", calidad, delta=None, delta_color=color)
            
            # Mostrar información detallada
            if info_gen.get('condiciones_periodo') or info_gen.get('advertencias'):
                with st.expander("📋 Detalles técnicos"):
                    if info_gen.get('condiciones_periodo'):
                        st.write("**Condiciones del período:**")
                        for cond in info_gen['condiciones_periodo']:
                            st.write(f"• {cond}")
                    
                    if info_gen.get('advertencias'):
                        st.write("**Advertencias:**")
                        for adv in info_gen['advertencias']:
                            st.write(f"• {adv}")
        
        # Crear dos columnas para visualización
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Visualización de números generados")
            
            # Mostrar primeros 10 números
            st.write("**Primeros 10 números:**", [f"{x:.6f}" for x in numeros[:10]])
            
            # Gráfico de línea
            fig, ax = plt.subplots(figsize=(10, 4))
            ax.plot(numeros[:100], 'b-', alpha=0.7)
            ax.set_title("Primeros 100 números generados")
            ax.set_xlabel("Índice")
            ax.set_ylabel("Valor")
            ax.grid(True, alpha=0.3)
            st.pyplot(fig)
            
            # Histograma
            fig2, ax2 = plt.subplots(figsize=(10, 4))
            ax2.hist(numeros, bins=20, edgecolor='black', alpha=0.7)
            ax2.set_title("Distribución de los números generados")
            ax2.set_xlabel("Valor")
            ax2.set_ylabel("Frecuencia")
            ax2.grid(True, alpha=0.3)
            st.pyplot(fig2)
        
        with col2:
            st.subheader("📊 Estadísticas descriptivas")
            stats_df = pd.DataFrame({
                'Estadístico': ['Media', 'Varianza', 'Desviación estándar', 'Mínimo', 'Máximo', 'Asimetría', 'Curtosis'],
                'Valor': [
                    f"{np.mean(numeros):.6f}",
                    f"{np.var(numeros):.6f}",
                    f"{np.std(numeros):.6f}",
                    f"{np.min(numeros):.6f}",
                    f"{np.max(numeros):.6f}",
                    f"{stats.skew(numeros):.6f}",
                    f"{stats.kurtosis(numeros):.6f}"
                ]
            })
            st.dataframe(stats_df, use_container_width=True)
            
            # Exportar datos
            st.subheader("💾 Exportar datos")
            df_export = pd.DataFrame({'numeros': numeros})
            csv = df_export.to_csv(index=False)
            st.download_button(
                label="📥 Descargar números como CSV",
                data=csv,
                file_name=f"numeros_aleatorios_{metodo}_{int(time.time())}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        # Pruebas estadísticas
        st.markdown("---")
        st.header("🧪 Pruebas estadísticas")
        
        # Selector de pruebas
        pruebas_seleccionadas = st.multiselect(
            "Selecciona las pruebas a realizar:",
            ["Promedios", "Frecuencia", "Series", "Kolmogorov-Smirnov", "Poker"],
            default=["Promedios", "Frecuencia"]
        )
        
        if st.button("⚡ Realizar pruebas seleccionadas", type="primary", use_container_width=True):
            resultados = {}
            
            # Verificar calidad de la muestra primero
            info_calidad = pruebas.verificar_calidad_muestra(
                numeros, 
                st.session_state.info_generacion['n_solicitado'] if st.session_state.info_generacion else len(numeros),
                st.session_state.info_generacion['periodo_real'] if st.session_state.info_generacion else len(numeros)
            )
            
            if info_calidad['calidad'] == "BAJA":
                st.warning("⚠️ La calidad de la muestra es BAJA. Los resultados pueden no ser confiables.")
            
            # Realizar pruebas
            for prueba in pruebas_seleccionadas:
                with st.spinner(f"Realizando prueba de {prueba}..."):
                    if prueba == "Promedios":
                        resultados[prueba] = pruebas.prueba_promedios(numeros)
                    elif prueba == "Frecuencia":
                        resultados[prueba] = pruebas.prueba_frecuencia(numeros)
                    elif prueba == "Series":
                        resultados[prueba] = pruebas.prueba_series(numeros)
                    elif prueba == "Kolmogorov-Smirnov":
                        resultados[prueba] = pruebas.prueba_kolmogorov_smirnov(numeros)
                    elif prueba == "Poker":
                        resultados[prueba] = pruebas.prueba_poker(numeros)
            
            # Mostrar resultados
            st.subheader("📋 Resultados de las pruebas")
            
            # Resumen general
            col1, col2, col3, col4 = st.columns(4)
            total_pruebas = len(resultados)
            pruebas_pasan = sum(1 for r in resultados.values() if r['resultado'] == "PASA")
            
            with col1:
                st.metric("Pruebas realizadas", total_pruebas)
            with col2:
                st.metric("Pruebas pasadas", pruebas_pasan)
            with col3:
                st.metric("Pruebas falladas", total_pruebas - pruebas_pasan)
            with col4:
                tasa_exito = (pruebas_pasan / total_pruebas * 100) if total_pruebas > 0 else 0
                st.metric("Tasa de éxito", f"{tasa_exito:.1f}%")
            
            # Detalles de cada prueba - CORREGIDO EL FORMATO
            for prueba, resultado in resultados.items():
                color = "green" if resultado['resultado'] == "PASA" else "red"
                icono = "✅" if resultado['resultado'] == "PASA" else "❌"
                
                # Usar markdown con HTML para el color
                st.markdown(f"### {icono} {prueba} - <span style='color:{color}'>{resultado['resultado']}</span>", unsafe_allow_html=True)
                
                col_a, col_b = st.columns(2)
                
                with col_a:
                    st.write(f"**Estadístico:** {resultado['estadistico']:.6f}")
                    st.write(f"**p-valor:** {resultado['p_valor']:.6f}")
                    
                    if 'interpretacion' in resultado:
                        st.write(f"**Interpretación:** {resultado['interpretacion']}")
                
                with col_b:
                    if prueba == "Promedios":
                        st.write(f"**Media observada:** {resultado['media']:.6f}")
                        st.write(f"**Intervalo confianza:** ({resultado['intervalo_confianza'][0]:.4f}, {resultado['intervalo_confianza'][1]:.4f})")
                    
                    elif prueba == "Frecuencia":
                        st.write(f"**Grados libertad:** {resultado['grados_libertad']}")
                        st.write(f"**χ² crítico:** {resultado['chi2_critico']:.4f}")
                    
                    elif prueba == "Series":
                        st.write(f"**Grados libertad:** {resultado['grados_libertad']}")
                        st.write(f"**χ² crítico:** {resultado['chi2_critico']:.4f}")
                    
                    elif prueba == "Kolmogorov-Smirnov":
                        st.write(f"**D crítico:** {resultado['d_critico']:.4f}")
                        st.write(f"**n:** {resultado['n']}")
                    
                    elif prueba == "Poker":
                        st.write(f"**Grados libertad:** {resultado['grados_libertad']}")
                        st.write(f"**χ² crítico:** {resultado.get('chi2_critico', 'N/A')}")
                
                # Información adicional para prueba de poker
                if prueba == "Poker" and 'categorias' in resultado:
                    st.write("**Distribución de categorías:**")
                    categorias_df = pd.DataFrame({
                        'Categoría': list(resultado['categorias'].keys()),
                        'Observado': list(resultado['categorias'].values()),
                        'Esperado': [resultado['probabilidades'][cat] * len(numeros) for cat in resultado['categorias'].keys()]
                    })
                    st.dataframe(categorias_df)
                
                st.markdown("---")
        
        # SIMULACIÓN DE FÚTBOL
        st.markdown("---")
        st.header("⚽ Simulación de Partido de Fútbol")
        
        with st.expander("Configurar simulación de fútbol", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Equipo Local")
                nombre_local = st.text_input("Nombre equipo local:", "Barcelona", key="futbol_local")
                prob_remate_local = st.slider("Probabilidad de remate (%):", 1, 100, 30, key="remate_local")
                prob_gol_local = st.slider("Probabilidad de gol (%):", 1, 100, 40, key="gol_local")
                
                st.info(f"**Estadísticas {nombre_local}:**")
                st.write(f"- Remate: {prob_remate_local}%")
                st.write(f"- Efectividad: {prob_gol_local}%")
                st.write(f"- Prob. gol por posesión: {prob_remate_local * prob_gol_local / 100:.1f}%")
            
            with col2:
                st.subheader("Equipo Visitante")
                nombre_visitante = st.text_input("Nombre equipo visitante:", "Real Madrid", key="futbol_visitante")
                prob_remate_visitante = st.slider("Probabilidad de remate (%):", 1, 100, 25, key="remate_visitante")
                prob_gol_visitante = st.slider("Probabilidad de gol (%):", 1, 100, 35, key="gol_visitante")
                
                st.info(f"**Estadísticas {nombre_visitante}:**")
                st.write(f"- Remate: {prob_remate_visitante}%")
                st.write(f"- Efectividad: {prob_gol_visitante}%")
                st.write(f"- Prob. gol por posesión: {prob_remate_visitante * prob_gol_visitante / 100:.1f}%")
            
            minutos_partido = st.slider("Duración del partido (minutos):", 10, 120, 90, key="minutos_partido")
        
        if st.button("🎮 Simular Partido de Fútbol", type="primary", use_container_width=True):
            with st.spinner("Simulando partido..."):
                # Crear simulación
                simulacion = SimulacionFutbol()
                simulacion.configurar_equipos(
                    nombre_local, prob_remate_local, prob_gol_local,
                    nombre_visitante, prob_remate_visitante, prob_gol_visitante
                )
                
                # Ejecutar simulación
                reporte_futbol = simulacion.simular_partido(numeros, minutos_partido)
                st.session_state.reporte_futbol = reporte_futbol
            
        # Mostrar resultados del fútbol si existen
        if st.session_state.reporte_futbol:
            reporte = st.session_state.reporte_futbol
            
            st.success(f"## 🏆 RESULTADO FINAL: {reporte['marcador']}")
            st.success(f"### {reporte['resultado_final']}")
            
            # Estadísticas del partido
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    f"Goles {nombre_local}",
                    reporte['estadisticas']['goles_local'],
                    delta=f"{reporte['estadisticas']['efectividad_local']:.1f}% efectividad"
                )
            
            with col2:
                st.metric(
                    f"Goles {nombre_visitante}",
                    reporte['estadisticas']['goles_visitante'],
                    delta=f"{reporte['estadisticas']['efectividad_visitante']:.1f}% efectividad"
                )
            
            with col3:
                st.metric(
                    f"Remates {nombre_local}",
                    reporte['estadisticas']['remates_local']
                )
            
            with col4:
                st.metric(
                    f"Remates {nombre_visitante}",
                    reporte['estadisticas']['remates_visitante']
                )
            
            # Gráfico de evolución
            st.subheader("📈 Evolución del Marcador")
            fig, ax = plt.subplots(figsize=(12, 6))
            
            minutos = list(range(1, minutos_partido + 1))
            goles_local_evol = [0] * minutos_partido
            goles_visitante_evol = [0] * minutos_partido
            
            # Reconstruir evolución
            goles_local = 0
            goles_visitante = 0
            for minuto in minutos:
                for evento in reporte['eventos']:
                    if evento['minuto'] == minuto and evento['tipo'] == 'gol':
                        if evento['equipo'] == 'local':
                            goles_local += 1
                        else:
                            goles_visitante += 1
                goles_local_evol[minuto-1] = goles_local
                goles_visitante_evol[minuto-1] = goles_visitante
            
            ax.plot(minutos, goles_local_evol, label=nombre_local, linewidth=2, color='blue')
            ax.plot(minutos, goles_visitante_evol, label=nombre_visitante, linewidth=2, color='red')
            
            # Marcar goles
            for minuto_gol in reporte['estadisticas']['minutos_con_gol']:
                if minuto_gol <= minutos_partido:
                    ax.axvline(x=minuto_gol, color='green', linestyle='--', alpha=0.5)
                    ax.text(minuto_gol, max(goles_local_evol + goles_visitante_evol) * 0.9, 
                           f'Gol {minuto_gol}', rotation=90, alpha=0.7)
            
            ax.set_xlabel('Minuto')
            ax.set_ylabel('Goles')
            ax.set_title('Evolución del Marcador')
            ax.legend()
            ax.grid(True, alpha=0.3)
            st.pyplot(fig)
            
            # Eventos del partido
            st.subheader("⏱️ Cronología del Partido")
            
            # Mostrar solo eventos importantes
            eventos_importantes = [e for e in reporte['eventos'] if e['tipo'] in ['gol', 'remate_fallado']]
            
            for evento in eventos_importantes[:20]:  # Mostrar primeros 20 eventos
                if evento['tipo'] == 'gol':
                    st.success(f"**Minuto {evento['minuto']}:** {evento['descripcion']}")
                    st.write(f"  *Números: Remate={evento['num_remate']:.1f}%, Gol={evento['num_gol']:.1f}%*")
                else:
                    st.info(f"**Minuto {evento['minuto']}:** {evento['descripcion']}")
            
            if len(eventos_importantes) > 20:
                st.info(f"Mostrando 20 de {len(eventos_importantes)} eventos importantes")
            
            # Números utilizados
            st.subheader("🔢 Números Aleatorios Utilizados")
            st.write(f"**Total de números utilizados:** {len(reporte['numeros_utilizados'])}")
            st.write(f"**Números por minuto:** 2 (1 para remate, 1 para gol)")
            
            # Mostrar tabla de ejemplo
            st.write("**Muestra de números utilizados (primeros 10 minutos):**")
            datos_tabla = []
            for i in range(0, min(20, len(reporte['numeros_utilizados'])), 2):
                datos_tabla.append({
                    'Minuto': (i // 2) + 1,
                    'Número Remate': f"{reporte['numeros_utilizados'][i] * 100:.2f}%",
                    'Número Gol': f"{reporte['numeros_utilizados'][i + 1] * 100:.2f}%"
                })
            
            st.dataframe(pd.DataFrame(datos_tabla))
            
            # Exportar resultados
            st.subheader("💾 Exportar Resultados del Partido")
            df_eventos = pd.DataFrame(reporte['eventos'])
            csv_eventos = df_eventos.to_csv(index=False)
            
            st.download_button(
                label="📥 Descargar cronología del partido",
                data=csv_eventos,
                file_name=f"partido_{nombre_local}_vs_{nombre_visitante}.csv",
                mime="text/csv"
            )
    
    else:
        # Pantalla de bienvenida
        st.markdown("""
        ## 🎯 Bienvenido al Simulador de Generadores de Números Aleatorios
        
        Este programa te permite:
        
        - **Generar** números pseudoaleatorios usando 5 métodos diferentes
        - **Analizar** la calidad de los generadores mediante el cálculo del período real
        - **Validar** la aleatoriedad mediante 5 pruebas estadísticas
        - **Simular** partidos de fútbol usando números aleatorios
        - **Importar/Exportar** datos para análisis externos
        
        ### 📝 Instrucciones rápidas:
        
        1. **Selecciona un método** de generación en el sidebar
        2. **Configura los parámetros** específicos del método elegido
        3. **Haz clic en "Generar números aleatorios"**
        4. **Selecciona las pruebas** estadísticas que deseas realizar
        5. **Configura y ejecuta** la simulación de fútbol
        6. **Analiza los resultados** y la calidad del generador
        
        ### 🔧 Parámetros recomendados para empezar:
        
        - **Mixto:** a=1664525, c=1013904223, m=2³²
        - **Multiplicativo:** a=1664525, m=2³²
        - **Cantidad de números:** 1000-10000 para pruebas rápidas
        """)
        
        # Ejemplo rápido
        if st.button("🚀 Ejemplo rápido: Generar 1000 números con método mixto"):
            st.session_state.metodo_actual = "Mixto"
            st.rerun()

if __name__ == "__main__":
    main()