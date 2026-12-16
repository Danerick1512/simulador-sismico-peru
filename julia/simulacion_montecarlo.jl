# =================================================
# SIMULACION DE MONTE CARLO DE SISMOS - VERSION JULIA
#   Mismo modelo y mismo generador congruencial que la version Python,
#   por lo que con la misma semilla se obtienen los mismos resultados.
#   Ejecutar:  julia simulacion_montecarlo.jl
# =================================================

# ================ GENERADOR CONGRUENCIAL MIXTO ===
const A = 1664525
const C = 1013904223
const M = 2^32
const X = Ref{Int64}(12345)

Semilla(X0) = (X[] = mod(Int64(X0), M))
# =================================================
function Random()
    X[] = mod(A * X[] + C, M)
    return (X[] + 0.5) / M
end
# =================================================
Uniforme(a, b) = a + (b - a) * Random()
Exponencial(L) = -log(Random()) / L
# =================================================
function Normal(Mu, Sigma)
    U1 = Random()
    U2 = Random()
    Z = sqrt(-2.0 * log(U1)) * cos(2.0 * pi * U2)
    return Mu + Sigma * Z
end

# ================ MODELO SISMICO =================
const LIMA_LON = -77.03
const LIMA_LAT = -12.05
const UMBRAL_SENTIDO = 0.1
const UMBRAL_FUERTE  = 0.5
const B_GR   = 1.0
const M_MIN  = 4.0
const M_MAX  = 8.8
const LAMBDA = 40.0
const LAT_MIN, LAT_MAX = -14.0, -10.0
const U_MAX  = 300.0
const ANGULO = 18.0
const H0, SIGMA_H = 8.0, 6.0

Radianes(g) = g * (pi / 180)
IndiceRelativo(Mg, D) = 10^(0.5 * (Mg - 5)) * exp(-0.004 * D) / (1 + D / 30)^1.2
LonFosa(lat) = -78.6 - 0.5 * (lat + 12.0)
# =================================================
function DistanciaKm(lon1, lat1, lon2, lat2)
    LatM = Radianes((lat1 + lat2) / 2)
    dx = (lon2 - lon1) * 111.32 * cos(LatM)
    dy = (lat2 - lat1) * 110.57
    return sqrt(dx * dx + dy * dy)
end
# =================================================
function MagnitudGR()
    U = Random()
    K = 1 - 10^(-B_GR * (M_MAX - M_MIN))
    return M_MIN - log10(1 - U * K) / B_GR
end
# =================================================
function ProbMayorIgual(m)
    K = 1 - 10^(-B_GR * (M_MAX - M_MIN))
    return (10^(-B_GR * (m - M_MIN)) - 10^(-B_GR * (M_MAX - M_MIN))) / K
end
# =================================================
function GenerarSismo()
    Mg  = MagnitudGR()
    Lat = Uniforme(LAT_MIN, LAT_MAX)
    U   = Uniforme(0, U_MAX)
    Lon = LonFosa(Lat) + U / (111.32 * cos(Radianes(Lat)))
    h   = H0 + U * tan(Radianes(ANGULO)) + Normal(0, SIGMA_H)
    h   = min(max(h, 5.0), 180.0)
    vP  = Normal(6.0, 0.25)
    vS  = vP / Normal(1.73, 0.04)
    d   = DistanciaKm(Lon, Lat, LIMA_LON, LIMA_LAT)
    D   = sqrt(d * d + h * h)
    Alerta = D / vS - D / vP
    return Mg, Alerta, IndiceRelativo(Mg, D)
end
# =================================================
function MonteCarlo(N, X0=2026)
    Semilla(X0)
    Fuertes = Sentidos = Mayor7 = PocaAlerta = 0
    SumaAlerta = 0.0
    for i in 1:N
        Mg, Alerta, I = GenerarSismo()
        Fuertes    += I >= UMBRAL_FUERTE
        Sentidos   += I >= UMBRAL_SENTIDO
        PocaAlerta += Alerta < 10.0
        Mayor7     += Mg >= 7.0
        SumaAlerta += Alerta
    end
    pF = Fuertes / N
    e = 1.96 * sqrt(pF * (1 - pF) / N)
    return (N=N, pSentido=Sentidos / N, pFuerte=pF, ic=(pF - e, pF + e),
            pPocaAlerta=PocaAlerta / N, pM7=Mayor7 / N, pM7Teo=ProbMayorIgual(7.0),
            AlertaMedia=SumaAlerta / N, FuertesAnio=LAMBDA * pF,
            P10Anios=1 - exp(-LAMBDA * pF * 10))
end
# =================================================
function SimulacionAnual(Anios=10000, X0=7)
    Semilla(X0)
    Conteo = zeros(Int, Anios)
    Total  = zeros(Int, Anios)
    Reloj = Exponencial(LAMBDA)
    while Reloj < Anios
        _, _, I = GenerarSismo()
        k = floor(Int, Reloj) + 1
        Total[k] += 1
        Conteo[k] += I >= UMBRAL_FUERTE
        Reloj += Exponencial(LAMBDA)
    end
    return Conteo, Total
end
# =================================================
function ImprimirHTML(Filas, Anual, Archivo)
    FF = open(Archivo, "w")
    write(FF, """<html><head><meta charset='utf-8'></head><body style='font-family:Arial'>
    <h1 align=center>Simulacion de Monte Carlo de sismos (Julia)</h1><hr>
    <table align=center border=1 cellspacing=0 cellpadding=7>
    <tr bgcolor=#C0C0C0><td>N</td><td>p(sentido)</td><td>p(fuerte)</td><td>P(M>=7) sim</td>
    <td>P(M>=7) teo</td><td>Alerta media (s)</td><td>Tiempo (s)</td></tr>\n""")
    for F in Filas
        R, T = F
        write(FF, "<tr><td bgcolor=#AFEEEE>$(R.N)</td><td bgcolor=#FFF8DC>$(round(R.pSentido, digits=6))</td>" *
                  "<td bgcolor=#FFE4E1>$(round(R.pFuerte, digits=6))</td><td bgcolor=#FFF8DC>$(round(R.pM7, digits=6))</td>" *
                  "<td bgcolor=#FFE4E1>$(round(R.pM7Teo, digits=6))</td><td bgcolor=#FFF8DC>$(round(R.AlertaMedia, digits=4))</td>" *
                  "<td bgcolor=#F0F0F0>$(round(T, digits=4))</td></tr>\n")
    end
    write(FF, "</table>\n<p align=center>$Anual</p></body></html>")
    close(FF)
end


# =================================================
# M O D U L O   P R I N C I P A L
# =================================================
println(" SIMULACION DE MONTE CARLO - SISMOS (JULIA) ")
println("============================================")
MonteCarlo(1000)                      # calentamiento (compilacion JIT)
Filas = []
for N in [10, 100, 1000, 10_000, 100_000, 1_000_000]
    T = @elapsed R = MonteCarlo(N)
    push!(Filas, (R, T))
    println(rpad(N, 10), " p(sentido)=", rpad(round(R.pSentido, digits=6), 10),
            " p(fuerte)=", rpad(round(R.pFuerte, digits=6), 10),
            " P(M>=7)=", rpad(round(R.pM7, digits=6), 10),
            " alerta=", rpad(round(R.AlertaMedia, digits=4), 9), " t=", round(T, digits=4), " s")
end
T = @elapsed Conteo, Total = SimulacionAnual(10000)
Anual = "Simulacion anual (10000 anios): media sismos/anio = $(sum(Total) / 10000), " *
        "fuertes/anio = $(sum(Conteo) / 10000), tiempo = $(round(T, digits=4)) s"
println(Anual)
mkpath(joinpath(@__DIR__, "..", "resultados"))
ImprimirHTML(Filas, Anual, joinpath(@__DIR__, "..", "resultados", "reporte_julia.html"))
println("Listo: resultados/reporte_julia.html")
