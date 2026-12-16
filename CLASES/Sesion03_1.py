import random


def AlignRight(SS,nn):
    return ' '*(nn-len(SS))+SS
#======================================================
print(" SIMULACION DE LA LEY DE LOS GRANDES NUMEROS   ")
print("===============================================")
print(" Experimento: Lanzamiento de una Moneda ")
print()
N  = [10,10000,1000000,5000000,10000000,30000000]
print("--------------------------------------------------------")
print("RESULTADOS DEL EXPERIMENTO: Frecuencias Relativas")
print("----------------------------------------------------------")
print("              N                 Cara               Sello")
print("----------------------------------------------------------")

FF = open("Sesion03_1.html", "w")
FF.write("<html>\n")
FF.write("<head></head>")
FF.write("<body>")
FF.write("<H1>Simulacion Lanzamiento de Monedas</H1>")
FF.write("<HR>")
FF.write("<table align=center border=1  cellspacing=0  cellpadding=7>")
FF.write("<tr bgcolor=#C0C0C0><td>N</td><td>Caras</td><td>Sellos</td></tr>")
for i in range(len(N)):
    N1 = 0
    N2 = 0
    for k in range(N[i]):
        E = 1 + int(random.random()*2)
        R = ("Cara" if E==1 else "Sello")
        #print(R + "\t",end='')
        if (E==1):
            N1 = N1 + 1
        else:
            N2 = N2 + 1
    FF.write("<tr>")
    FF.write("<td bgcolor=#AFEEEE>"  + str(N[i])     + "</td>")
    FF.write("<td bgcolor=#FFF8DC>"  + str(N1/N[i])  + "</td>")
    FF.write("<td bgcolor=#FFE4E1>"  + str(N2/N[i])  + "</td>")
    FF.write("</tr>")
    print( AlignRight(str(N[i]),15) + ' ' + AlignRight(str(N1/N[i]),20) + ' ' + AlignRight(str(N2/N[i]),20) )
print("--------------------------------------------------------")
FF.write("</table>")
FF.write("</body>")
FF.write("</html>")
FF.close()

