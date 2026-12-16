#=================================================
# MODELO SISMICO SIMPLIFICADO (DETERMINISTA)
#=================================================
# Entradas : M (magnitud), h (profundidad km), d (distancia epicentral km)
# Salidas  : D (distancia hipocentral), tP, tS, alerta = tS - tP, indice I
#=================================================
import math

VP  = 6.0      # km/s  velocidad onda P (valor de referencia en roca)
VS  = 3.5      # km/s  velocidad onda S
UMBRAL_SENTIDO = 0.1  # I >= 0.1 => "sismo sentido" dentro del modelo
UMBRAL_FUERTE  = 0.5  # I >= 0.5 => "sacudida fuerte" dentro del modelo

# Lima (Plaza de Armas) como punto de observacion por defecto
LIMA_LON = -77.03
LIMA_LAT = -12.05


#=================================================
def DistanciaHipocentral(d, h):
    return math.sqrt(d * d + h * h)
#=================================================
def TiemposLlegada(D, vP=VP, vS=VS):
    tP = D / vP
    tS = D / vS
    return tP, tS, tS - tP
#=================================================
def IndiceRelativo(M, D):
    # Indice pedagogico NO calibrado (crece con M, decrece con D)
    return 10 ** (0.5 * (M - 5)) * math.exp(-0.004 * D) / (1 + D / 30) ** 1.2
#=================================================
def RadioSuperficie(v, t, h):
    # Radio horizontal del frente de onda en superficie
    R = v * t
    return math.sqrt(R * R - h * h) if R >= h else 0.0
#=================================================
def DistanciaKm(lon1, lat1, lon2, lat2):
    # Aproximacion equirectangular (suficiente para < 500 km)
    LatM = math.radians((lat1 + lat2) / 2)
    dx = (lon2 - lon1) * 111.32 * math.cos(LatM)
    dy = (lat2 - lat1) * 110.57
    return math.sqrt(dx * dx + dy * dy)
#=================================================
def Nivel(I):
    if I >= UMBRAL_FUERTE:
        return "FUERTE"
    if I >= UMBRAL_SENTIDO:
        return "SENTIDO"
    return "LEVE"
#=================================================
def Escenario(M, h, d, vP=VP, vS=VS):
    D = DistanciaHipocentral(d, h)
    tP, tS, Alerta = TiemposLlegada(D, vP, vS)
    I = IndiceRelativo(M, D)
    return {"M": M, "h": h, "d": d, "D": D, "tP": tP, "tS": tS,
            "Alerta": Alerta, "I": I}


#=================================================
# M O D U L O   P R I N C I P A L
#=================================================
if __name__ == "__main__":
    E = Escenario(6.0, 30.0, 80.0)
    print("ESCENARIO DE PRUEBA: M=6, h=30 km, d=80 km")
    print("==========================================")
    for k in ["D", "tP", "tS", "Alerta", "I"]:
        print(f"{k:8s} = {E[k]:.3f}")
