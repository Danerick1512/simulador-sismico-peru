#=================================================
# REPORTES EN HTML (mismo estilo de las sesiones de clase)
#=================================================
import datetime

COLORES = ["#AFEEEE", "#FFF8DC", "#FFE4E1", "#F0F0F0", "#E6E6FA", "#F5FFFA"]


#=================================================
def TablaHTML(Titulo, Encabezados, Filas):
    S = f"<h2>{Titulo}</h2>\n"
    S += "<table align=center border=1 cellspacing=0 cellpadding=7>\n"
    S += "<tr bgcolor=#C0C0C0>" + "".join(f"<td><b>{e}</b></td>" for e in Encabezados) + "</tr>\n"
    for Fila in Filas:
        S += "<tr>"
        for j, v in enumerate(Fila):
            if isinstance(v, float):
                v = f"{v:.6f}"
            elif isinstance(v, bool):
                v = "NO SE RECHAZA H0" if v else "SE RECHAZA H0"
            S += f"<td bgcolor={COLORES[j % len(COLORES)]}>{v}</td>"
        S += "</tr>\n"
    S += "</table>\n"
    return S
#=================================================
def ImagenHTML(Archivo, Pie):
    return (f"<p align=center><img src='{Archivo}' width=720><br>"
            f"<i>{Pie}</i></p>\n")
#=================================================
def GuardarHTML(Archivo, Titulo, Bloques):
    FF = open(Archivo, "w", encoding="utf-8")
    FF.write("<html>\n<head><meta charset='utf-8'><title>" + Titulo + "</title></head>\n")
    FF.write("<body style='font-family:Arial'>\n")
    FF.write(f"<h1 align=center>{Titulo}</h1>\n")
    FF.write(f"<p align=center>Generado: {datetime.datetime.now():%Y-%m-%d %H:%M}</p><hr>\n")
    for B in Bloques:
        FF.write(B)
    FF.write("</body>\n</html>")
    FF.close()
