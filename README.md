# 🎲 Simulación Digital

[![CI](https://github.com/Cgonzp/simulacion-digital-python/actions/workflows/ci.yml/badge.svg)](https://github.com/Cgonzp/simulacion-digital-python/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Tests](https://img.shields.io/badge/tests-405%20passed-brightgreen)
![License](https://img.shields.io/badge/license-MIT-green)

Generadores de números pseudoaleatorios, pruebas estadísticas y simulación de partidos de fútbol, con interfaz web interactiva en Streamlit.

## ✨ Características

- **5 generadores** de números pseudoaleatorios:
  - Congruencial lineal mixto (Hull–Dobell completo)
  - Congruencial multiplicativo (potencia de 2 y primo)
  - Congruencial aditivo (Fibonacci retrasado)
  - Fibonacci retrasado (suma/resta/multiplicación)
  - Compuesto multiplicativo (combinación de dos generadores)
- **5 pruebas estadísticas**:
  - Promedios (Z bilateral sobre la media)
  - Frecuencia (χ² de uniformidad)
  - Series (χ² de independencia entre pares)
  - Kolmogorov–Smirnov (bondad de ajuste)
  - Poker (χ² sobre patrones de dígitos, configurable 3/4/5)
- **Cálculo del período real** de cada generador (Hull–Dobell, orden multiplicativo, simulación).
- **Análisis de calidad** de la muestra con detección de problemas y sugerencias.
- **Simulación de partidos de fútbol** basada en los números generados.
- **Exportación** de números, resultados de pruebas y eventos del partido en CSV.
- **Interfaz web** con 4 pestañas: Generación, Pruebas, Fútbol, Export.
- **405 tests** unitarios y de integración, cobertura >85%.

## 🏗️ Arquitectura

```mermaid
graph TD
    A[app.py<br/>Streamlit entrypoint] --> B[src/ui/<br/>Sidebar + Tabs]
    B --> C[src/simulacion/<br/>Orquestación]
    C --> D[src/generadores/<br/>5 generadores]
    C --> E[src/estadistica/<br/>5 pruebas]
    C --> F[src/utils/<br/>Matemáticas]
    B --> G[src/visualizacion/<br/>Gráficos matplotlib]
    E --> F
    D --> F
```

Capas:

| Capa | Módulo | Responsabilidad |
|---|---|---|
| UI | `src/ui/`, `app.py` | Interfaz Streamlit. Sin lógica de negocio. |
| Orquestación | `src/simulacion/` | Pipeline generar → validar → probar → resumir → fútbol. |
| Dominio | `src/generadores/`, `src/estadistica/`, `src/utils/` | Lógica pura, sin Streamlit. |
| Visualización | `src/visualizacion/` | Funciones que devuelven `matplotlib.figure.Figure`. |
📦 Instalación
Requisitos
Python 3.10+ (probado en 3.11)

pip

(Opcional) Git para clonar

Pasos
```bash
# 1. Clonar
git clone https://github.com/Cgonzp/simulacion-digital-python.git
cd simulacion-digital-python

# 2. Crear entorno virtual
python -m venv .venv

# 3. Activar (Windows PowerShell)
.venv\Scripts\Activate.ps1
# (Linux/macOS)
source .venv/bin/activate

# 4. Instalar dependencias
pip install -r requirements.txt

# 5. Verificar que todo funciona
pytest tests/
ruff check src/ tests/ app.py
```
🚀 Uso
Arrancar la aplicación
```bash
# Recomendado (funciona incluso si streamlit.exe está bloqueado)
python -m streamlit run app.py
```
Se abrirá el navegador en http://localhost:8501.

⚠️ Windows 11 con Smart App Control: si streamlit run app.py da error "Control de aplicaciones bloqueó este archivo", usa siempre python -m streamlit run app.py. Es el workaround oficial de Streamlit.

Flujo típico
Configura el generador en el sidebar (método + parámetros + N).

Pulsa 🎲 Generar números.

Navega por las pestañas:

📊 Generación: métricas, calidad, gráficos, primeros números.

🧪 Pruebas: ajusta α, k, dígitos y re-corre. Ve resultados con p-valores.

⚽ Fútbol: configura equipos y simula un partido. Ve marcador, gráficos y goles.

💾 Export: descarga 3 CSVs (números, pruebas, eventos).

Uso programático
```python
from src.generadores import GeneradorCongruencialMixto
from src.simulacion import ConfiguracionPruebas, ejecutar_simulacion
from src.simulacion.futbol import ConfiguracionPartido, simular_partido

# 1. Generar y correr pruebas
g = GeneradorCongruencialMixto(1, 1664525, 1013904223, 2**32)
reporte = ejecutar_simulacion(g, n=2000, config=ConfiguracionPruebas(alpha=0.05))

print(f"Calidad: {reporte.calidad['calidad']}")
print(f"Resumen: {reporte.resumen.como_dict()}")

# 2. Simular un partido
config = ConfiguracionPartido(
    nombre_local="Barcelona",
    nombre_visitante="Real Madrid",
    prob_remate_local=35.0, prob_gol_local=45.0,
    prob_remate_visitante=30.0, prob_gol_visitante=40.0,
    total_minutos=90,
)
partido = simular_partido(reporte.numeros, config)
print(f"Marcador: {partido.marcador} ({partido.resultado_final})")
```
📁 Estructura del proyecto
```text
simulacion-digital-python/
├── app.py                          # Entrypoint Streamlit
├── requirements.txt
├── pyproject.toml
├── README.md
├── LICENSE
├── .gitignore
├── .github/
│   └── workflows/
│       └── ci.yml                  # CI con pytest + ruff
├── docs/
│   └── legacy/
│       ├── monolito_original.py    # Versión inicial (histórico)
│       └── app_v1_intermedia.py    # Versión intermedia (histórico)
├── src/
│   ├── __init__.py
│   ├── utils/
│   │   ├── matematicas.py          # gcd, factorizar, Hull-Dobell, orden...
│   │   └── __init__.py
│   ├── generadores/
│   │   ├── base.py                 # GeneradorBase, InfoGeneracion
│   │   ├── mixto.py
│   │   ├── multiplicativo.py
│   │   ├── aditivo.py
│   │   ├── fibonacci.py
│   │   ├── compuesto.py
│   │   └── __init__.py
│   ├── estadistica/
│   │   ├── base.py                 # ResultadoPrueba
│   │   ├── validaciones.py
│   │   ├── chi_cuadrado.py
│   │   ├── resumen.py              # ResumenPruebas
│   │   ├── promedios.py
│   │   ├── frecuencia.py
│   │   ├── series.py
│   │   ├── kolmogorov_smirnov.py
│   │   ├── poker.py
│   │   └── __init__.py
│   ├── simulacion/
│   │   ├── base.py                 # ReporteCompleto, ConfiguracionPruebas
│   │   ├── ejecutor.py             # 4 funciones granulares
│   │   ├── futbol.py               # simular_partido
│   │   └── __init__.py
│   ├── visualizacion/
│   │   ├── distribucion.py
│   │   ├── frecuencias.py
│   │   ├── serie_temporal.py
│   │   ├── resumen.py
│   │   ├── futbol.py
│   │   └── __init__.py
│   └── ui/
│       ├── state.py                # AppState
│       ├── utils.py
│       ├── sidebar.py
│       ├── tabs/
│       │   ├── generacion.py
│       │   ├── pruebas.py
│       │   ├── futbol.py
│       │   ├── export.py
│       │   └── __init__.py
│       └── __init__.py
└── tests/
    ├── test_matematicas.py
    ├── test_base.py
    ├── test_generador_mixto.py
    ├── test_generador_multiplicativo.py
    ├── test_generador_aditivo.py
    ├── test_generador_fibonacci.py
    ├── test_generador_compuesto.py
    ├── test_integracion_generadores.py
    ├── test_resultado_prueba.py
    ├── test_validaciones.py
    ├── test_chi_cuadrado.py
    ├── test_resumen.py
    ├── test_promedios.py
    ├── test_frecuencia.py
    ├── test_series.py
    ├── test_kolmogorov_smirnov.py
    ├── test_poker.py
    ├── test_integracion_estadistica.py
    ├── test_simulacion_base.py
    ├── test_ejecutor.py
    ├── test_simulacion_futbol.py
    ├── test_visualizacion.py
    ├── test_ui_state.py
    ├── test_ui_utils.py
    ├── test_ui_tabs_generacion.py
    ├── test_ui_tabs_pruebas.py
    ├── test_ui_tabs_futbol.py
    ├── test_ui_tabs_export.py
    └── __init__.py
```
🧪 Tests
```bash
# Todos los tests
pytest tests/ -v

# Con cobertura
pytest tests/ --cov=src --cov-report=term-missing

# Un archivo específico
pytest tests/test_generador_mixto.py -v
```
Estado actual: 405 tests passed, cobertura ~85-90% en src/.

🧹 Linter
```bash
ruff check src/ tests/ app.py
```
🐛 Troubleshooting
"Application Control blocked this file" (Windows 11)
Síntoma: streamlit run app.py falla con error de Smart App Control.

Solución: usa python -m streamlit run app.py (evita el binario streamlit.exe).

"Permission denied" al crear el venv
Síntoma: py -3.11 -m venv .venv falla con Permission denied en python.exe.

Causa: Smart App Control bloquea la copia de python.exe en carpetas sincronizadas con OneDrive.

Soluciones (en orden):

Cierra Streamlit, desactiva y reactiva el venv.

Mueve el proyecto fuera de OneDrive (ej. C:\dev\).

Añade exclusión en Windows Defender para la carpeta del proyecto.

Los gráficos de fútbol muestran cajitas ▯ en vez de emojis
Causa: DejaVu Sans (fuente por defecto de matplotlib) no tiene glifos para ⚽ y 🎯.

Solución: ya resuelto en el código — usamos ● y ○ en los gráficos (los emojis se mantienen en el texto de Streamlit).

🤝 Contribuciones
Este es un proyecto académico. Las contribuciones son bienvenidas vía issues y pull requests.

📄 Licencia
MIT — ver LICENSE para detalles.

👤 Autor
Cristian Gonzalez

GitHub: @Cgonzp

🙏 Agradecimientos
Streamlit por la UI.

SciPy por las distribuciones estadísticas.

Matplotlib por los gráficos.
