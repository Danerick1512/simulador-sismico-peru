#=================================================
# GENERADOR CONGRUENCIAL MIXTO Y PRUEBAS ESTADISTICAS
#       X(n+1) = (A*X(n) + C) mod M
#       U(n)   = X(n) / M        U ~ Uniforme(0,1)
#=================================================
# Parametros (Numerical Recipes): cumplen Hull-Dobell
#   C impar (C y M primos relativos)
#   A-1 divisible por 4 (M multiplo de 4) y por 2
#   => periodo completo M = 2^32
#=================================================
import math

A = 1664525
C = 1013904223
M = 2**32
X = [12345]          # estado actual del generador (lista para poder modificarlo)


#=================================================
def Semilla(X0):
    X[0] = int(X0) % M
#=================================================
def Random():
    # Devuelve U en (0,1). Se evita U=0 para poder usar log(U)
    X[0] = (A * X[0] + C) % M
    return (X[0] + 0.5) / M
#=================================================
def Uniforme(a, b):
    return a + (b - a) * Random()
#=================================================
def Exponencial(Lambda):
    # Transformada inversa: F(t)=1-e^(-L t)  =>  t = -ln(U)/L
    return -math.log(Random()) / Lambda
#=================================================
def Normal(Mu, Sigma):
    # Metodo de Box-Muller
    U1 = Random()
    U2 = Random()
    Z = math.sqrt(-2.0 * math.log(U1)) * math.cos(2.0 * math.pi * U2)
    return Mu + Sigma * Z
#=================================================
def GenerarLista(N):
    return [Random() for _ in range(N)]


#=================================================
# P R U E B A S   E S T A D I S T I C A S
#=================================================
def PruebaMedia(U):
    # H0: media = 1/2.  Z = (media-1/2)*sqrt(12N)
    N = len(U)
    Media = sum(U) / N
    Z = (Media - 0.5) * math.sqrt(12 * N)
    return Media, Z, abs(Z) <= 1.96
#=================================================
def PruebaVarianza(U):
    N = len(U)
    Media = sum(U) / N
    Var = sum((u - Media) ** 2 for u in U) / (N - 1)
    # Intervalo aproximado al 95% para la varianza muestral (teorica 1/12)
    Err = 1.96 * math.sqrt(1 / 180) / math.sqrt(N)   # Var(S^2) ~ (mu4 - s^4)/N, mu4=1/80
    return Var, abs(Var - 1 / 12) <= Err
#=================================================
def PruebaChiCuadrado(U, K=10):
    # H0: U ~ Uniforme(0,1), K intervalos
    N = len(U)
    O = [0] * K
    for u in U:
        O[min(int(u * K), K - 1)] += 1
    E = N / K
    Chi2 = sum((o - E) ** 2 / E for o in O)
    Critico = {9: 16.919, 19: 30.144}[K - 1]       # alfa = 0.05
    return Chi2, Critico, Chi2 <= Critico, O
#=================================================
def PruebaKS(U):
    # Kolmogorov-Smirnov: D = max|F_n(x) - x|
    N = len(U)
    S = sorted(U)
    D = 0.0
    for i in range(N):
        D = max(D, (i + 1) / N - S[i], S[i] - i / N)
    Critico = 1.36 / math.sqrt(N)                    # alfa = 0.05, N grande
    return D, Critico, D <= Critico
#=================================================
def PruebaCorridas(U):
    # Corridas arriba/abajo. Z = (R - (2N-1)/3) / sqrt((16N-29)/90)
    N = len(U)
    R = 1
    for i in range(1, N - 1):
        if (U[i] > U[i - 1]) != (U[i + 1] > U[i]):
            R += 1
    Media = (2 * N - 1) / 3
    Desv = math.sqrt((16 * N - 29) / 90)
    Z = (R - Media) / Desv
    return R, Z, abs(Z) <= 1.96
#=================================================
def BateriaPruebas(N=10000, X0=12345):
    Semilla(X0)
    U = GenerarLista(N)
    Res = []
    m, z, ok = PruebaMedia(U)
    Res.append(["Media", f"media = {m:.5f}", f"|Z| = {abs(z):.3f} <= 1.96", ok])
    v, ok = PruebaVarianza(U)
    Res.append(["Varianza", f"var = {v:.5f} (teorica 0.08333)", "intervalo 95%", ok])
    c, cc, ok, _ = PruebaChiCuadrado(U, 10)
    Res.append(["Chi-cuadrado (10 clases)", f"X2 = {c:.3f}", f"critico = {cc}", ok])
    d, dc, ok = PruebaKS(U)
    Res.append(["Kolmogorov-Smirnov", f"D = {d:.5f}", f"critico = {dc:.5f}", ok])
    r, z, ok = PruebaCorridas(U)
    Res.append(["Corridas arriba/abajo", f"R = {r}", f"|Z| = {abs(z):.3f} <= 1.96", ok])
    return U, Res


#=================================================
# M O D U L O   P R I N C I P A L
#=================================================
if __name__ == "__main__":
    print("GENERADOR CONGRUENCIAL MIXTO")
    print("==================================")
    print("   X(n+1) = (A.X(n) + C) mod M")
    print(f"   A={A}  C={C}  M=2^32")
    print("==================================")
    U, Res = BateriaPruebas(10000, 12345)
    for Fila in Res:
        print(f"{Fila[0]:28s} {Fila[1]:32s} {Fila[2]:26s} {'NO SE RECHAZA H0' if Fila[3] else 'SE RECHAZA H0'}")
