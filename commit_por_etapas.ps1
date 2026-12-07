# =============================================================================
# commit_por_etapas.ps1
# =============================================================================

$ErrorActionPreference = "Stop"

Write-Host "`n=== Commits por etapa ===`n" -ForegroundColor Cyan

# --- Verificación de rama ----------------------------------------------------

if (-not (Test-Path ".git")) {
    Write-Host "ERROR: no hay .git" -ForegroundColor Red
    exit 1
}

$branch = git branch --show-current
if ($branch -ne "main") {
    Write-Host "ERROR: estás en rama '$branch', cambia a 'main'" -ForegroundColor Red
    exit 1
}

# --- Commit 1: Setup ---------------------------------------------------------

Write-Host "`n[1/7] chore: setup inicial" -ForegroundColor Green
git add .gitignore LICENSE requirements.txt pyproject.toml README.md
git commit -m "chore: setup inicial (config del proyecto)" -m ".gitignore, LICENSE (MIT), requirements.txt, pyproject.toml (config pytest+ruff), README.md (docs completa con Mermaid)."

# --- Commit 2: Utils ---------------------------------------------------------

Write-Host "`n[2/7] feat(utils): matemáticas" -ForegroundColor Green
git add src/__init__.py src/utils/ tests/__init__.py tests/test_matematicas.py
git commit -m "feat(utils): utilidades matemáticas puras" -m "gcd, mcm, factorizar, factores_unicos, es_primo, euler_phi, calcular_orden (con max_iter), es_raiz_primitiva, cumple_hull_dobell, es_potencia_de_dos, simular_periodo_mixto. 57 tests, cobertura 100%."

# --- Commit 3: Generadores ---------------------------------------------------

Write-Host "`n[3/7] feat(generadores)" -ForegroundColor Green
git add src/generadores/
git add tests/test_base.py
git add tests/test_generador_mixto.py
git add tests/test_generador_multiplicativo.py
git add tests/test_generador_aditivo.py
git add tests/test_generador_fibonacci.py
git add tests/test_generador_compuesto.py
git add tests/test_integracion_generadores.py
git commit -m "feat(generadores): 5 generadores con contrato común" -m "GeneradorBase (ABC), InfoGeneracion, detectar_ciclo. 5 generadores: mixto, multiplicativo, aditivo, fibonacci, compuesto. Corrige 10 bugs del monolito original. 81 tests, cobertura 100%."

# --- Commit 4: Estadística ---------------------------------------------------

Write-Host "`n[4/7] feat(estadistica)" -ForegroundColor Green
git add src/estadistica/
git add tests/test_resultado_prueba.py
git add tests/test_chi_cuadrado.py
git add tests/test_validaciones.py
git add tests/test_resumen.py
git add tests/test_promedios.py
git add tests/test_frecuencia.py
git add tests/test_series.py
git add tests/test_kolmogorov_smirnov.py
git add tests/test_poker.py
git add tests/test_integracion_estadistica.py
git commit -m "feat(estadistica): 5 pruebas + validaciones" -m "ResultadoPrueba, ResumenPruebas, helper chi-cuadrado. 5 pruebas: promedios, frecuencia, series, kolmogorov_smirnov, poker (3/4/5 dígitos). validaciones: muestra, alpha, n_minimo, calidad_muestra. 110 tests."

# --- Commit 5: Simulación ----------------------------------------------------

Write-Host "`n[5/7] feat(simulacion)" -ForegroundColor Green
git add src/simulacion/
git add tests/test_simulacion_base.py
git add tests/test_ejecutor.py
git add tests/test_simulacion_futbol.py
git commit -m "feat(simulacion): orquestación + fútbol" -m "ReporteCompleto, ConfiguracionPruebas. ejecutor.py con 4 funciones granulares. futbol.py con simular_partido, ConfiguracionPartido, ReportePartido, EventoPartido. 58 tests."

# --- Commit 6: Visualización -------------------------------------------------

Write-Host "`n[6/7] feat(visualizacion)" -ForegroundColor Green
git add src/visualizacion/
git add tests/test_visualizacion.py
git commit -m "feat(visualizacion): gráficos matplotlib" -m "distribucion (histograma vs U(0,1)), frecuencias (barras obs vs esp), serie_temporal, resumen (barras PASA/FALLA con p-valores), futbol (evolución + timeline). 42 tests."

# --- Commit 7: UI + CI -------------------------------------------------------

Write-Host "`n[7/7] feat(ui)" -ForegroundColor Green
git add src/ui/ app.py
git add tests/test_ui_state.py
git add tests/test_ui_utils.py
git add tests/test_ui_tabs_generacion.py
git add tests/test_ui_tabs_pruebas.py
git add tests/test_ui_tabs_futbol.py
git add tests/test_ui_tabs_export.py
git add .github/ docs/
git commit -m "feat(ui): interfaz Streamlit con 4 tabs + CI" -m "app.py con 4 tabs (Generación, Pruebas, Fútbol, Export). AppState (session_state tipado), sidebar, 4 tabs, utils. .github/workflows/ci.yml (pytest + ruff en 3.10/3.11/3.12). 41 tests. docs/legacy/ con versiones históricas."

# --- Verificación final ------------------------------------------------------

Write-Host "`n=== Listo ===" -ForegroundColor Cyan
Write-Host "`nHistorial:" -ForegroundColor Yellow
git log --oneline --graph

Write-Host "`nEstado:" -ForegroundColor Yellow
git status --short