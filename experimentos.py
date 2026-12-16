#=================================================
# EXPERIMENTOS DE SIMULACION (genera tablas HTML y graficos)
#   python experimentos.py   ->  carpeta resultados/
#=================================================
import os
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import generador_congruencial as gc
import modelo_sismico as ms
import simulacion_montecarlo as mc
import reportes_html as rh

CARPETA = "resultados"


#=================================================
def Figura(Nombre):
    Ruta = os.path.join(CARPETA, Nombre)
    plt.tight_layout()
    plt.savefig(Ruta, dpi=130)
    plt.close()
    return Nombre
#=================================================
def ExperimentoGenerador():
    U, Res = gc.BateriaPruebas(10000, 12345)
    plt.figure(figsize=(9, 3.6))
    plt.subplot(1, 2, 1)
    plt.hist(U, bins=20, color="#4C72B0", edgecolor="white")
    plt.axhline(len(U) / 20, color="red", ls="--", label="Frecuencia esperada")
    plt.title("Histograma de U (N=10 000)")
    plt.legend(fontsize=8)
    plt.subplot(1, 2, 2)
    plt.scatter(U[:-1:2][:3000], U[1::2][:3000], s=2, color="#55A868")
    plt.title("Pares (U_i, U_i+1)")
    plt.xlabel("U_i"); plt.ylabel("U_i+1")
    Img = Figura("fig_generador.png")
    return rh.TablaHTML("Pruebas del generador congruencial mixto (alfa = 0.05)",
                        ["Prueba", "Estadistico", "Criterio", "Decision"], Res) + \
           rh.ImagenHTML(Img, "Uniformidad e independencia del generador"), Res
#=================================================
def ExperimentoDistribuciones(Lista):
    M = [e["M"] for e in Lista]
    plt.figure(figsize=(9, 3.6))
    plt.subplot(1, 2, 1)
    Bins = [4 + 0.25 * i for i in range(20)]
    plt.hist(M, bins=Bins, color="#C44E52", edgecolor="white", log=True, label="Simulado")
    Teo = [len(M) * (mc.ProbMayorIgual(b) - mc.ProbMayorIgual(b + 0.25)) for b in Bins[:-1]]
    plt.plot([b + 0.125 for b in Bins[:-1]], Teo, "k.-", label="Gutenberg-Richter")
    plt.xlabel("Magnitud"); plt.ylabel("Frecuencia (log)")
    plt.title("Magnitudes simuladas")
    plt.legend(fontsize=8)
    plt.subplot(1, 2, 2)
    plt.hist([e["Alerta"] for e in Lista], bins=40, color="#8172B2", edgecolor="white")
    plt.axvline(10, color="red", ls="--", label="10 s")
    plt.xlabel("tS - tP (s)"); plt.ylabel("Frecuencia")
    plt.title("Tiempo de alerta potencial en Lima")
    plt.legend(fontsize=8)
    return rh.ImagenHTML(Figura("fig_distribuciones.png"),
                         "Magnitudes (escala log) y tiempo entre ondas P y S")
#=================================================
def ExperimentoMapa(Lista):
    plt.figure(figsize=(6.5, 6))
    Muestra = Lista[:6000]
    Col = {"LEVE": "#BBBBBB", "SENTIDO": "#F0A030", "FUERTE": "#D62728"}
    for Niv in ["LEVE", "SENTIDO", "FUERTE"]:
        P = [e for e in Muestra if ms.Nivel(e["I"]) == Niv]
        plt.scatter([e["Lon"] for e in P], [e["Lat"] for e in P],
                    s=[2 + (e["M"] - 4) ** 2.5 for e in P], c=Col[Niv],
                    alpha=0.6, label=f"{Niv} ({len(P)})")
    Lat = [mc.LAT_MIN, mc.LAT_MAX]
    plt.plot([mc.LonFosa(l) for l in Lat], Lat, "k--", label="Fosa (idealizada)")
    plt.plot(ms.LIMA_LON, ms.LIMA_LAT, "b*", ms=16, label="Lima")
    plt.xlabel("Longitud"); plt.ylabel("Latitud")
    plt.title("Epicentros simulados (6000) y nivel en Lima")
    plt.legend(fontsize=8, loc="lower left")
    plt.gca().set_aspect("equal")
    return rh.ImagenHTML(Figura("fig_mapa.png"), "Mapa de epicentros simulados")
#=================================================
def ExperimentoConvergencia():
    Filas = mc.Convergencia()
    N = [f[0] for f in Filas]
    plt.figure(figsize=(9, 3.6))
    plt.subplot(1, 2, 1)
    plt.semilogx(N, [f[1] for f in Filas], "o-", label="p(fuerte) estimada")
    plt.fill_between(N, [max(f[2], 0) for f in Filas], [f[3] for f in Filas], alpha=0.25, label="IC 95%")
    plt.xlabel("N"); plt.title("Convergencia p(sacudida fuerte)")
    plt.legend(fontsize=8)
    plt.subplot(1, 2, 2)
    plt.semilogx(N, [f[4] for f in Filas], "o-", label="P(M>=7) simulada")
    plt.axhline(Filas[0][5], color="red", ls="--", label="P(M>=7) teorica")
    plt.xlabel("N"); plt.title("Validacion contra Gutenberg-Richter")
    plt.legend(fontsize=8)
    Img = Figura("fig_convergencia.png")
    return rh.TablaHTML("Ley de los grandes numeros: convergencia de las estimaciones",
                        ["N", "p(fuerte)", "IC95 inf", "IC95 sup", "P(M>=7) sim",
                         "P(M>=7) teo", "Alerta media (s)", "Tiempo (s)"], Filas) + \
           rh.ImagenHTML(Img, "Convergencia de Monte Carlo"), Filas
#=================================================
def ExperimentoAnual(Anios=10000):
    Conteo, Total = mc.SimulacionAnual(Anios)
    Media, Var, Chi2, Crit, Ok, Tabla = mc.PruebaPoisson(Total)
    Al1 = sum(1 for c in Conteo if c > 0) / Anios
    plt.figure(figsize=(9, 3.6))
    plt.subplot(1, 2, 1)
    plt.hist(Total, bins=range(min(Total), max(Total) + 2), color="#4C72B0", edgecolor="white", label="Simulado")
    Ks = list(range(min(Total), max(Total) + 1))
    plt.plot([k + 0.5 for k in Ks], [Anios * math.exp(-mc.LAMBDA + k * math.log(mc.LAMBDA) - math.lgamma(k + 1)) for k in Ks],
             "r-", label="Poisson(40)")
    plt.xlabel("Sismos M>=4 por anio"); plt.title("Sismos por anio")
    plt.legend(fontsize=8)
    plt.subplot(1, 2, 2)
    Mx = max(Conteo)
    plt.bar(range(Mx + 1), [Conteo.count(k) / Anios for k in range(Mx + 1)], color="#D62728")
    plt.xlabel("Sacudidas fuertes en Lima por anio"); plt.ylabel("Proporcion de anios")
    plt.title(f"{Anios} anios simulados")
    Img = Figura("fig_anual.png")
    Resumen = [["Media sismos/anio", Media], ["Varianza sismos/anio", Var],
               ["Chi-cuadrado Poisson", Chi2], ["Critico (alfa 0.05)", Crit],
               ["Decision", Ok], ["Media sacudidas fuertes/anio", sum(Conteo) / Anios],
               ["P(al menos 1 fuerte en un anio)", Al1]]
    return rh.TablaHTML(f"Simulacion dinamica de {Anios} anios (proceso de Poisson)",
                        ["Indicador", "Valor"], Resumen) + \
           rh.TablaHTML("Prueba chi-cuadrado: sismos por anio vs Poisson(40)",
                        ["Desde", "Hasta", "Observado", "Esperado"], Tabla) + \
           rh.ImagenHTML(Img, "Resultados de la simulacion anual"), Resumen, Tabla
#=================================================
def ExperimentoSensibilidad():
    # Variacion del valor b de Gutenberg-Richter
    Filas = []
    Original = mc.B_GR
    for b in [0.8, 0.9, 1.0, 1.1, 1.2]:
        mc.B_GR = b
        R, _ = mc.MonteCarlo(100000, Guardar=False)
        Filas.append([b, R["pSentido"], R["pFuerte"], R["FuertesAnio"], R["P10Anios"]])
    mc.B_GR = Original
    return rh.TablaHTML("Analisis de sensibilidad al valor b (N = 100 000)",
                        ["b", "p(sentido)", "p(fuerte)", "Fuertes/anio", "P(>=1 fuerte en 10 anios)"], Filas), Filas


#=================================================
# M O D U L O   P R I N C I P A L
#=================================================
if __name__ == "__main__":
    os.makedirs(CARPETA, exist_ok=True)
    print("Ejecutando experimentos...")
    B1, ResGen = ExperimentoGenerador()
    R, Lista = mc.MonteCarlo(100000)
    Resumen = [[k, (f"[{v[0]:.5f}, {v[1]:.5f}]" if isinstance(v, tuple) else v)] for k, v in R.items()]
    B2 = rh.TablaHTML("Monte Carlo con N = 100 000 sismos (semilla 2026)", ["Indicador", "Valor"], Resumen)
    B3 = ExperimentoDistribuciones(Lista)
    B4 = ExperimentoMapa(Lista)
    B5, Conv = ExperimentoConvergencia()
    B6, Anual, TablaP = ExperimentoAnual()
    B7, Sens = ExperimentoSensibilidad()
    rh.GuardarHTML(os.path.join(CARPETA, "reporte_simulacion.html"),
                   "Simulacion de Monte Carlo de sismos - Costa central del Peru",
                   [B1, B2, B3, B4, B5, B6, B7])
    for f in Conv:
        print(f)
    for f in Sens:
        print(f)
    for f in Anual:
        print(f)
    print("Listo: resultados/reporte_simulacion.html")
