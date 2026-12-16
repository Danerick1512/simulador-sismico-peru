#=================================================
#  SIMULADOR EDUCATIVO DE PROPAGACION SISMICA - PERU
#  Modelos y Simulacion - UNMSM FISI
#=================================================
#  Pestanas:
#   1. Escenario      : animacion de ondas P y S + sismograma sintetico
#   2. Monte Carlo    : N sismos aleatorios, mapa, histogramas, convergencia
#   3. Simulacion anual: proceso de Poisson a lo largo de muchos anios
#   4. Generador      : pruebas del generador congruencial mixto
#=================================================
import math
import os
import webbrowser
import tkinter as tk
from tkinter import ttk, messagebox

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import generador_congruencial as gc
import modelo_sismico as ms
import simulacion_montecarlo as mc
import reportes_html as rh

COLOR_P = "royalblue"
COLOR_S = "darkorange"
COLOR_NIVEL = {"LEVE": "#9E9E9E", "SENTIDO": "#F0A030", "FUERTE": "#D62728"}


#=================================================
def Sismograma(E, Dt=0.05, X0=99):
    # Sismograma sintetico: ruido + llegada P + llegada S (envolventes exponenciales)
    gc.Semilla(X0)
    Tf = E["tS"] + 25
    T, Y = [], []
    Amp = min(E["I"], 3.0)
    t = 0.0
    while t <= Tf:
        y = gc.Normal(0, 0.02)
        if t >= E["tP"]:
            tau = t - E["tP"]
            y += 0.35 * Amp * math.exp(-tau / 4) * math.sin(2 * math.pi * 3.0 * tau)
        if t >= E["tS"]:
            tau = t - E["tS"]
            y += 1.0 * Amp * math.exp(-tau / 6) * math.sin(2 * math.pi * 1.2 * tau)
        T.append(t)
        Y.append(y)
        t += Dt
    return T, Y
#=================================================
def EntradaValor(Padre, Texto, Valor, Fila, Col, Ancho=10):
    tk.Label(Padre, text=Texto).grid(row=Fila, column=Col, padx=5, sticky="e")
    e = tk.Entry(Padre, width=Ancho, justify="center")
    e.insert(0, str(Valor))
    e.grid(row=Fila, column=Col + 1, padx=5, pady=3)
    return e


#=================================================
#  P E S T A N A   1 :  E S C E N A R I O
#=================================================
class PestanaEscenario:
    def __init__(self, Padre, Raiz):
        self.Raiz, self.Tarea = Raiz, None
        Panel = tk.Frame(Padre)
        Panel.pack(pady=6)
        self.eM = EntradaValor(Panel, "Magnitud", 6.0, 0, 0)
        self.eH = EntradaValor(Panel, "Profundidad (km)", 30, 0, 2)
        self.eD = EntradaValor(Panel, "Distancia (km)", 80, 0, 4)
        tk.Button(Panel, text="Simular", width=10, command=self.Iniciar).grid(row=0, column=6, padx=8)

        self.Lienzo = tk.Canvas(Padre, width=900, height=260, bg="white")
        self.Lienzo.pack(padx=10, pady=4)
        self.Resultado = tk.Label(Padre, text="Ingresa los valores y pulsa Simular.", font=("Arial", 10, "bold"))
        self.Resultado.pack(pady=3)

        self.Fig = Figure(figsize=(9, 2.4), dpi=90)
        self.Ax = self.Fig.add_subplot(111)
        self.Canvas = FigureCanvasTkAgg(self.Fig, Padre)
        self.Canvas.get_tk_widget().pack(padx=10, pady=4)

    def Iniciar(self):
        try:
            M, h, d = float(self.eM.get()), float(self.eH.get()), float(self.eD.get())
            if not (3 <= M <= 9 and 1 <= h <= 150 and 1 <= d <= 300):
                raise ValueError
        except ValueError:
            messagebox.showerror("Datos invalidos",
                                 "Magnitud: 3 a 9; profundidad: 1 a 150 km; distancia: 1 a 300 km.")
            return
        if self.Tarea is not None:
            self.Raiz.after_cancel(self.Tarea)
        self.E = ms.Escenario(M, h, d)
        self.T, self.Y = Sismograma(self.E)
        self.t = 0.0
        self.Animar()

    def Animar(self):
        c, E = self.Lienzo, self.E
        c.delete("all")
        # escala: corte vertical (x = distancia, y = profundidad)
        Esc = min(760 / max(E["d"] * 1.1, 40), 185 / E["h"])   # misma escala en x e y
        X0, Y0 = 70, 60                      # epicentro en superficie
        Hx, Hy = X0, Y0 + E["h"] * Esc       # hipocentro
        Ex = X0 + E["d"] * Esc               # observador
        c.create_rectangle(0, Y0, 900, 260, fill="#F3E9DC", outline="")
        c.create_line(0, Y0, 900, Y0, fill="#8D6E63", width=2)
        EscY = Esc
        for v, Col, Nom in [(ms.VP, COLOR_P, "P"), (ms.VS, COLOR_S, "S")]:
            R = v * self.t
            if R > 0:
                c.create_oval(Hx - R * Esc, Hy - R * EscY, Hx + R * Esc, Hy + R * EscY, outline=Col, width=2)
        c.create_oval(Hx - 6, Hy - 6, Hx + 6, Hy + 6, fill="red")
        c.create_text(Hx + 75, Hy, text=f"Hipocentro ({E['h']:.0f} km)")
        c.create_line(X0, Y0 - 8, X0, Y0 + 8, width=3)
        c.create_text(X0, Y0 - 18, text="Epicentro")
        Col = "#FFD9D9" if self.t >= E["tS"] else ("#FFF3C6" if self.t >= E["tP"] else "#EEEEEE")
        c.create_rectangle(Ex - 18, Y0 - 34, Ex + 18, Y0, fill=Col)
        c.create_polygon(Ex - 24, Y0 - 34, Ex, Y0 - 54, Ex + 24, Y0 - 34, fill="#777777")
        c.create_text(Ex, Y0 + 14, text=f"Vivienda ({E['d']:.0f} km)")
        c.create_text(600, 235, font=("Arial", 11, "bold"), text=(
            "Llego la onda S: sacudida principal" if self.t >= E["tS"] else
            "Llego la onda P: quedan %.1f s antes de la onda S" % (E["tS"] - self.t) if self.t >= E["tP"]
            else "Ondas en camino"))
        Niv = ms.Nivel(E["I"])
        self.Resultado.config(fg=COLOR_NIVEL[Niv], text=(
            f"t = {self.t:5.1f} s  |  D = {E['D']:.1f} km  |  tP = {E['tP']:.1f} s  |  tS = {E['tS']:.1f} s  |  "
            f"Alerta = {E['Alerta']:.1f} s  |  Indice = {E['I']:.3f} ({Niv})"))
        self.DibujarSismograma()
        if self.t < E["tS"] + 12:
            self.t += 0.5
            self.Tarea = self.Raiz.after(50, self.Animar)
        else:
            self.Tarea = None

    def DibujarSismograma(self):
        Ax, E = self.Ax, self.E
        Ax.clear()
        k = int(self.t / 0.05)
        Ax.plot(self.T[:k], self.Y[:k], color="black", lw=0.7)
        Ax.axvline(E["tP"], color=COLOR_P, ls="--", label="llegada P")
        Ax.axvline(E["tS"], color=COLOR_S, ls="--", label="llegada S")
        Ax.set_xlim(0, self.T[-1])
        Lim = max(0.1, min(E["I"], 3.0) * 1.3)
        Ax.set_ylim(-Lim, Lim)
        Ax.set_xlabel("tiempo (s)")
        Ax.set_title("Sismograma sintetico en la vivienda", fontsize=9)
        Ax.legend(fontsize=7, loc="upper left")
        self.Fig.tight_layout()
        self.Canvas.draw()


#=================================================
#  P E S T A N A   2 :  M O N T E   C A R L O
#=================================================
class PestanaMonteCarlo:
    def __init__(self, Padre):
        Panel = tk.Frame(Padre)
        Panel.pack(pady=6)
        self.eN = EntradaValor(Panel, "N sismos", 20000, 0, 0)
        self.eX = EntradaValor(Panel, "Semilla", 2026, 0, 2)
        self.eL = EntradaValor(Panel, "Lambda (sismos/anio)", mc.LAMBDA, 0, 4)
        self.eB = EntradaValor(Panel, "valor b", mc.B_GR, 0, 6)
        tk.Button(Panel, text="Ejecutar", width=10, command=self.Ejecutar).grid(row=0, column=8, padx=6)
        tk.Button(Panel, text="Reporte HTML", command=self.Reporte).grid(row=0, column=9, padx=2)
        self.Texto = tk.Label(Padre, text="", justify="left", font=("Consolas", 9))
        self.Texto.pack()
        self.Fig = Figure(figsize=(10, 5.2), dpi=88)
        self.Canvas = FigureCanvasTkAgg(self.Fig, Padre)
        self.Canvas.get_tk_widget().pack(padx=6, pady=4)
        self.R = None

    def Ejecutar(self):
        try:
            N, X0 = int(self.eN.get()), int(self.eX.get())
            mc.LAMBDA, mc.B_GR = float(self.eL.get()), float(self.eB.get())
            if not (10 <= N <= 500000 and mc.LAMBDA > 0 and 0.5 <= mc.B_GR <= 1.5):
                raise ValueError
        except ValueError:
            messagebox.showerror("Datos invalidos", "N: 10 a 500000; lambda > 0; b entre 0.5 y 1.5.")
            return
        self.R, L = mc.MonteCarlo(N, X0)
        R = self.R
        self.Texto.config(text=(
            f"p(sentido) = {R['pSentido']:.5f}    p(fuerte) = {R['pFuerte']:.5f}  IC95 [{R['icFuerte'][0]:.5f}, {R['icFuerte'][1]:.5f}]\n"
            f"P(M>=7) simulada = {R['pM7']:.5f}  teorica = {R['pM7Teo']:.5f}    alerta media = {R['AlertaMedia']:.2f} s"
            f"    p(alerta < 10 s) = {R['pPocaAlerta']:.4f}\n"
            f"sacudidas fuertes/anio = {R['FuertesAnio']:.3f}    P(>=1 en 1 anio) = {R['P1Anio']:.3f}"
            f"    P(>=1 en 10 anios) = {R['P10Anios']:.3f}"))
        F = self.Fig
        F.clear()
        A1 = F.add_subplot(2, 2, 1)
        Mu = L[:5000]
        for Niv in ["LEVE", "SENTIDO", "FUERTE"]:
            P = [e for e in Mu if ms.Nivel(e["I"]) == Niv]
            A1.scatter([e["Lon"] for e in P], [e["Lat"] for e in P], s=4, c=COLOR_NIVEL[Niv], label=Niv)
        A1.plot([mc.LonFosa(mc.LAT_MIN), mc.LonFosa(mc.LAT_MAX)], [mc.LAT_MIN, mc.LAT_MAX], "k--", lw=1)
        A1.plot(ms.LIMA_LON, ms.LIMA_LAT, "b*", ms=12)
        A1.set_title("Epicentros (max. 5000)", fontsize=9)
        A1.legend(fontsize=6, loc="lower left")
        A2 = F.add_subplot(2, 2, 2)
        A2.hist([e["M"] for e in L], bins=30, log=True, color="#C44E52")
        A2.set_title("Magnitudes (Gutenberg-Richter)", fontsize=9)
        A3 = F.add_subplot(2, 2, 3)
        A3.hist([e["Alerta"] for e in L], bins=40, color="#8172B2")
        A3.set_title("Tiempo de alerta tS - tP (s)", fontsize=9)
        A4 = F.add_subplot(2, 2, 4)
        Acum, Xs, Ys = 0, [], []
        Paso = max(1, N // 400)
        for i, e in enumerate(L):
            Acum += e["I"] >= ms.UMBRAL_SENTIDO
            if (i + 1) % Paso == 0:
                Xs.append(i + 1)
                Ys.append(Acum / (i + 1))
        A4.plot(Xs, Ys, color="#55A868")
        A4.set_xscale("log")
        A4.set_title("Convergencia de p(sentido)", fontsize=9)
        F.tight_layout()
        self.Canvas.draw()

    def Reporte(self):
        if self.R is None:
            messagebox.showinfo("Reporte", "Primero ejecuta la simulacion.")
            return
        os.makedirs("resultados", exist_ok=True)
        self.Fig.savefig("resultados/montecarlo_gui.png", dpi=110)
        Filas = [[k, (f"[{v[0]:.5f}, {v[1]:.5f}]" if isinstance(v, tuple) else v)] for k, v in self.R.items()]
        rh.GuardarHTML("resultados/reporte_montecarlo.html", "Reporte de Monte Carlo",
                       [rh.TablaHTML("Resultados", ["Indicador", "Valor"], Filas),
                        rh.ImagenHTML("montecarlo_gui.png", "Graficos de la simulacion")])
        webbrowser.open("file://" + os.path.abspath("resultados/reporte_montecarlo.html"))


#=================================================
#  P E S T A N A   3 :  S I M U L A C I O N   A N U A L
#=================================================
class PestanaAnual:
    def __init__(self, Padre):
        Panel = tk.Frame(Padre)
        Panel.pack(pady=6)
        self.eA = EntradaValor(Panel, "Anios a simular", 5000, 0, 0)
        self.eX = EntradaValor(Panel, "Semilla", 7, 0, 2)
        tk.Button(Panel, text="Ejecutar", width=10, command=self.Ejecutar).grid(row=0, column=4, padx=6)
        self.Texto = tk.Label(Padre, text="", justify="left", font=("Consolas", 9))
        self.Texto.pack()
        self.Fig = Figure(figsize=(10, 4.6), dpi=88)
        self.Canvas = FigureCanvasTkAgg(self.Fig, Padre)
        self.Canvas.get_tk_widget().pack(padx=6, pady=4)

    def Ejecutar(self):
        try:
            Anios, X0 = int(self.eA.get()), int(self.eX.get())
            if not (10 <= Anios <= 50000):
                raise ValueError
        except ValueError:
            messagebox.showerror("Datos invalidos", "Anios: 10 a 50000.")
            return
        Conteo, Total = mc.SimulacionAnual(Anios, X0)
        Media, Var, Chi2, Crit, Ok, _ = mc.PruebaPoisson(Total)
        self.Texto.config(text=(
            f"Sismos/anio: media = {Media:.2f}, varianza = {Var:.2f} (Poisson: media = varianza = {mc.LAMBDA})\n"
            f"Chi-cuadrado = {Chi2:.3f}  critico = {Crit}  ->  {'NO se rechaza' if Ok else 'SE rechaza'} H0: Poisson\n"
            f"Sacudidas fuertes/anio = {sum(Conteo) / Anios:.4f}   anios con al menos una = {sum(1 for c in Conteo if c) / Anios:.4f}"))
        F = self.Fig
        F.clear()
        A1 = F.add_subplot(1, 2, 1)
        A1.hist(Total, bins=range(min(Total), max(Total) + 2), color="#4C72B0")
        Ks = list(range(min(Total), max(Total) + 1))
        A1.plot([k + 0.5 for k in Ks],
                [Anios * math.exp(-mc.LAMBDA + k * math.log(mc.LAMBDA) - math.lgamma(k + 1)) for k in Ks], "r-")
        A1.set_title("Sismos por anio vs Poisson", fontsize=9)
        A2 = F.add_subplot(1, 2, 2)
        Ventana = Conteo[:200]
        A2.bar(range(len(Ventana)), Ventana, color="#D62728")
        A2.set_title("Sacudidas fuertes en Lima (primeros 200 anios)", fontsize=9)
        A2.set_xlabel("anio")
        F.tight_layout()
        self.Canvas.draw()


#=================================================
#  P E S T A N A   4 :  G E N E R A D O R
#=================================================
class PestanaGenerador:
    def __init__(self, Padre):
        Panel = tk.Frame(Padre)
        Panel.pack(pady=6)
        self.eN = EntradaValor(Panel, "N numeros", 10000, 0, 0)
        self.eX = EntradaValor(Panel, "Semilla X0", 12345, 0, 2)
        tk.Button(Panel, text="Probar", width=10, command=self.Ejecutar).grid(row=0, column=4, padx=6)
        tk.Label(Padre, text=f"X(n+1) = ({gc.A}*X(n) + {gc.C}) mod 2^32", font=("Consolas", 10)).pack()
        self.Tabla = ttk.Treeview(Padre, columns=("p", "e", "c", "d"), show="headings", height=5)
        for k, t, w in [("p", "Prueba", 200), ("e", "Estadistico", 250), ("c", "Criterio", 200), ("d", "Decision", 170)]:
            self.Tabla.heading(k, text=t)
            self.Tabla.column(k, width=w)
        self.Tabla.pack(pady=4)
        self.Fig = Figure(figsize=(10, 3.4), dpi=88)
        self.Canvas = FigureCanvasTkAgg(self.Fig, Padre)
        self.Canvas.get_tk_widget().pack(padx=6, pady=4)

    def Ejecutar(self):
        try:
            N, X0 = int(self.eN.get()), int(self.eX.get())
            if not (100 <= N <= 1000000):
                raise ValueError
        except ValueError:
            messagebox.showerror("Datos invalidos", "N: 100 a 1000000.")
            return
        U, Res = gc.BateriaPruebas(N, X0)
        self.Tabla.delete(*self.Tabla.get_children())
        for f in Res:
            self.Tabla.insert("", "end", values=(f[0], f[1], f[2], "No se rechaza H0" if f[3] else "Se rechaza H0"))
        F = self.Fig
        F.clear()
        A1 = F.add_subplot(1, 2, 1)
        A1.hist(U, bins=20, color="#4C72B0", edgecolor="white")
        A1.axhline(N / 20, color="red", ls="--")
        A1.set_title("Histograma", fontsize=9)
        A2 = F.add_subplot(1, 2, 2)
        A2.scatter(U[:-1:2][:3000], U[1::2][:3000], s=2, color="#55A868")
        A2.set_title("Pares consecutivos", fontsize=9)
        F.tight_layout()
        self.Canvas.draw()


#=================================================
def Prevencion():
    messagebox.showinfo("Prevencion segun INDECI",
        "ANTES: Conoce las zonas seguras de tu domicilio y prepara tu mochila de emergencia.\n\n"
        "DURANTE: Manten la calma y protegete en una zona segura. "
        "Si el movimiento es muy fuerte, agachate, cubrete y sujetate.\n\n"
        "DESPUES: Evacua hacia el punto de reunion indicado cerca de tu domicilio.\n\n"
        "Recuerda: los segundos entre la onda P y la S (alerta) son tu tiempo para protegerte.\n\n"
        "Fuente: www.gob.pe/indeci")


#=================================================
# M O D U L O   P R I N C I P A L
#=================================================
if __name__ == "__main__":
    Raiz = tk.Tk()
    Raiz.title("Simulador educativo de propagacion sismica - Peru")
    Cab = tk.Frame(Raiz)
    Cab.pack(fill="x", pady=6)
    tk.Label(Cab, text="SIMULADOR DE SISMOS - PERU", font=("Arial", 14, "bold")).pack(side="left", padx=12)
    tk.Button(Cab, text="Prevencion (INDECI)", command=Prevencion).pack(side="right", padx=12)
    Libro = ttk.Notebook(Raiz)
    Libro.pack(fill="both", expand=True, padx=6, pady=6)
    Paginas = {}
    for Nombre in ["1. Escenario", "2. Monte Carlo", "3. Simulacion anual", "4. Generador"]:
        Paginas[Nombre] = tk.Frame(Libro)
        Libro.add(Paginas[Nombre], text=Nombre)
    PestanaEscenario(Paginas["1. Escenario"], Raiz)
    PestanaMonteCarlo(Paginas["2. Monte Carlo"])
    PestanaAnual(Paginas["3. Simulacion anual"])
    PestanaGenerador(Paginas["4. Generador"])
    Raiz.mainloop()
