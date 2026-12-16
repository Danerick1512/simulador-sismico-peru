#=================================================
# SIMULACION DE MONTE CARLO DE SISMOS EN LA COSTA CENTRAL DEL PERU
#=================================================
# Variables aleatorias (todas generadas con el generador congruencial):
#   Magnitud M      : Gutenberg-Richter truncada (transformada inversa)
#   Ocurrencia      : Proceso de Poisson (tiempos entre sismos exponenciales)
#   Latitud         : Uniforme a lo largo de la fosa
#   Distancia a fosa: Uniforme hacia el continente
#   Profundidad h   : geometria de subduccion + ruido Normal (Box-Muller)
#   Velocidades     : vP ~ Normal(6.0, 0.25) ; vP/vS ~ Normal(1.73, 0.04)
#=================================================
import math
import time
import generador_congruencial as gc
import modelo_sismico as ms

# ---- Parametros del modelo (supuestos documentados en el informe) ----
B_GR    = 1.0      # valor b de Gutenberg-Richter
M_MIN   = 4.0
M_MAX   = 8.8
LAMBDA  = 40.0     # sismos M>=4 por anio en la zona de estudio
LAT_MIN = -14.0
LAT_MAX = -10.0
U_MAX   = 300.0    # km desde la fosa hacia el continente
ANGULO  = 18.0     # grados, buzamiento medio de la placa de Nazca (idealizado)
H0      = 8.0      # km, profundidad en la fosa
SIGMA_H = 6.0      # km, ruido de profundidad


#=================================================
def LonFosa(lat):
    # Fosa idealizada paralela a la costa central (orientacion NO-SE)
    return -78.6 - 0.5 * (lat + 12.0)
#=================================================
def MagnitudGR():
    # F(m) = (1 - 10^(-b(m-Mmin))) / (1 - 10^(-b(Mmax-Mmin)))
    U = gc.Random()
    K = 1 - 10 ** (-B_GR * (M_MAX - M_MIN))
    return M_MIN - math.log10(1 - U * K) / B_GR
#=================================================
def ProbMayorIgual(m):
    # Probabilidad teorica P(M >= m) de la G-R truncada
    K = 1 - 10 ** (-B_GR * (M_MAX - M_MIN))
    return (10 ** (-B_GR * (m - M_MIN)) - 10 ** (-B_GR * (M_MAX - M_MIN))) / K
#=================================================
def GenerarSismo(LonObs=ms.LIMA_LON, LatObs=ms.LIMA_LAT):
    M   = MagnitudGR()
    Lat = gc.Uniforme(LAT_MIN, LAT_MAX)
    U   = gc.Uniforme(0, U_MAX)
    Lon = LonFosa(Lat) + U / (111.32 * math.cos(math.radians(Lat)))
    h   = H0 + U * math.tan(math.radians(ANGULO)) + gc.Normal(0, SIGMA_H)
    h   = min(max(h, 5.0), 180.0)
    vP  = gc.Normal(6.0, 0.25)
    vS  = vP / gc.Normal(1.73, 0.04)
    d   = ms.DistanciaKm(Lon, Lat, LonObs, LatObs)
    E   = ms.Escenario(M, h, d, vP, vS)
    E["Lon"], E["Lat"], E["vP"], E["vS"] = Lon, Lat, vP, vS
    return E
#=================================================
def IntervaloConfianza(p, N):
    e = 1.96 * math.sqrt(p * (1 - p) / N)
    return p - e, p + e
#=================================================
def MonteCarlo(N, X0=2026, Guardar=True, AlertaMin=10.0):
    # Simula N sismos independientes y estima probabilidades
    gc.Semilla(X0)
    Lista = []
    Fuertes = 0
    Sentidos = 0
    PocaAlerta = 0
    Mayor7 = 0
    SumaAlerta = 0.0
    AlertaF = 0.0
    PocaAlertaF = 0
    for i in range(N):
        E = GenerarSismo()
        if E["I"] >= ms.UMBRAL_FUERTE:
            Fuertes += 1
            AlertaF += E["Alerta"]
            PocaAlertaF += E["Alerta"] < AlertaMin
        if E["I"] >= ms.UMBRAL_SENTIDO:
            Sentidos += 1
        if E["Alerta"] < AlertaMin:
            PocaAlerta += 1
        if E["M"] >= 7.0:
            Mayor7 += 1
        SumaAlerta += E["Alerta"]
        if Guardar:
            Lista.append(E)
    pF = Fuertes / N
    R = {"N": N,
         "pFuerte": pF, "icFuerte": IntervaloConfianza(pF, N),
         "pSentido": Sentidos / N,
         "pPocaAlerta": PocaAlerta / N,
         "pM7": Mayor7 / N, "pM7Teo": ProbMayorIgual(7.0),
         "AlertaMedia": SumaAlerta / N,
         "AlertaMediaFuertes": AlertaF / Fuertes if Fuertes else 0.0,
         "pPocaAlertaFuertes": PocaAlertaF / Fuertes if Fuertes else 0.0,
         "SentidosAnio": LAMBDA * Sentidos / N,
         "FuertesAnio": LAMBDA * pF,
         "P1Anio": 1 - math.exp(-LAMBDA * pF),
         "P10Anios": 1 - math.exp(-LAMBDA * pF * 10)}
    return R, Lista
#=================================================
def Convergencia(ListaN=(10, 100, 1000, 10000, 100000, 1000000), X0=2026):
    # Ley de los grandes numeros: la frecuencia relativa se estabiliza
    Filas = []
    for N in ListaN:
        T0 = time.perf_counter()
        R, _ = MonteCarlo(N, X0, Guardar=False)
        Filas.append([N, R["pFuerte"], R["icFuerte"][0], R["icFuerte"][1],
                      R["pM7"], R["pM7Teo"], R["AlertaMedia"],
                      time.perf_counter() - T0])
    return Filas
#=================================================
def SimulacionAnual(Anios=10000, X0=7, Lambda=LAMBDA):
    # Simulacion dinamica de eventos discretos: reloj avanza con
    # tiempos exponenciales (proceso de Poisson) y se cuentan los
    # sismos "fuertes" en Lima por cada anio simulado.
    gc.Semilla(X0)
    Conteo = [0] * Anios
    Total = [0] * Anios
    Reloj = gc.Exponencial(Lambda)
    while Reloj < Anios:
        E = GenerarSismo()
        k = int(Reloj)
        Total[k] += 1
        if E["I"] >= ms.UMBRAL_FUERTE:
            Conteo[k] += 1
        Reloj += gc.Exponencial(Lambda)
    return Conteo, Total
#=================================================
def PruebaPoisson(Total, Lambda=LAMBDA):
    # Chi-cuadrado: numero de sismos por anio ~ Poisson(Lambda)?
    N = len(Total)
    Media = sum(Total) / N
    Var = sum((x - Media) ** 2 for x in Total) / (N - 1)
    # clases agrupadas: <=30, 31..34, ..., >=50 (4 en 4)
    Lim = list(range(30, 51, 4))
    def Pois(k):
        return math.exp(-Lambda + k * math.log(Lambda) - math.lgamma(k + 1))
    Clases = []
    Ant = -1
    for L in Lim:
        Clases.append((Ant + 1, L))
        Ant = L
    Clases.append((Ant + 1, 10**6))
    Chi2 = 0.0
    Tabla = []
    for (a, b) in Clases:
        O = sum(1 for x in Total if a <= x <= b)
        if b == 10**6:
            P = 1 - sum(Pois(k) for k in range(0, a))
        else:
            P = sum(Pois(k) for k in range(a, b + 1))
        E = N * P
        Chi2 += (O - E) ** 2 / E
        Tabla.append([a, b, O, E])
    gl = len(Clases) - 1
    Critico = {6: 12.592, 7: 14.067}[gl]
    return Media, Var, Chi2, Critico, Chi2 <= Critico, Tabla


#=================================================
# M O D U L O   P R I N C I P A L
#=================================================
if __name__ == "__main__":
    print(" SIMULACION DE MONTE CARLO - SISMOS COSTA CENTRAL ")
    print("===================================================")
    R, L = MonteCarlo(20000)
    for k, v in R.items():
        print(f"{k:12s} : {v}")
    print("\nSIMULACION ANUAL (Proceso de Poisson)")
    C, T = SimulacionAnual(2000)
    print("Media sismos/anio:", sum(T) / len(T), " Media fuertes/anio:", sum(C) / len(C))
    print(PruebaPoisson(T)[:5])
