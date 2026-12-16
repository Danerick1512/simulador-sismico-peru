# Simulador educativo de propagación sísmica – Perú

Proyecto final del curso **Modelos y Simulación** (UNMSM – FISI).

Simulador de sismos en la costa central del Perú que combina un **modelo determinista** de
propagación de ondas P y S con una **simulación estocástica de Monte Carlo** (Gutenberg-Richter,
proceso de Poisson, Box-Muller) alimentada por un **generador congruencial mixto propio**.
El núcleo de Monte Carlo también está implementado en **Julia** y, con la misma semilla,
reproduce exactamente los resultados de Python.

## Archivos
| Archivo | Contenido |
|---|---|
| `main_simulador_sismico.py` | Interfaz Tkinter con 4 pestañas: escenario animado + sismograma, Monte Carlo, simulación anual, generador |
| `generador_congruencial.py` | X(n+1) = (A·X(n) + C) mod 2^32, uniforme, exponencial, normal y 5 pruebas estadísticas |
| `modelo_sismico.py` | Distancia hipocentral, tiempos tP/tS, tiempo de alerta, índice relativo |
| `simulacion_montecarlo.py` | Generación de sismos aleatorios, Monte Carlo, convergencia, simulación anual, prueba de Poisson |
| `reportes_html.py` | Tablas HTML con el estilo de las sesiones de clase |
| `experimentos.py` | Ejecuta todos los experimentos y genera `resultados/reporte_simulacion.html` y las figuras |
| `julia/simulacion_montecarlo.jl` | Versión Julia del Monte Carlo y de la simulación anual |
| `CLASES/` | Material del curso usado como referencia de estilo |

## Ejecución
```
pip install matplotlib
python main_simulador_sismico.py      # interfaz
python experimentos.py                 # tablas y gráficos del informe
julia julia/simulacion_montecarlo.jl   # versión Julia
```
Julia para Windows: `winget install julia -s msstore` o https://julialang.org/downloads/
