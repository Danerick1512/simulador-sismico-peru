import random


def AlignRight(SS,nn):
    return ' '*(nn-len(SS))+SS
#======================================================
print(" SIMULACION DE LA LEY DE LOS GRANDES NUMEROS   ")
print("===============================================")
print(" Experimento: Lanzamiento de un Dado")
print()
N  = [10,10000,1000000,5000000,10000000,30000000]
print("--------------------------------------------------------")
print("RESULTADOS DEL EXPERIMENTO: Frecuencias Relativas")
print("-----------------------------------------------------------------------------")
print("         N          1          2          3          4          5          6")
print("-----------------------------------------------------------------------------")
FF = open("Sesion03_2.html", "w")
FF.write("<html>\n")
FF.write("<head></head>")
FF.write("<body>")
FF.write("<H1>Simulacion Lanzamiento de Monedas</H1>")
FF.write("<HR>")
FF.write("<table align=center border=1  cellspacing=0  cellpadding=7>")
FF.write("<tr bgcolor=#C0C0C0><td>N</td><td>1</td><td>2</td><td>3</td><td>4</td><td>5</td><td>6</td></tr>")
for i in range(len(N)):
    N1 = 0
    N2 = 0
    N3 = 0
    N4 = 0
    N5 = 0
    N6 = 0
    for k in range(N[i]):
        E = 1 + int(random.random()*6)
        if (E==1):
            N1 = N1 + 1
        elif(E==2):
            N2 = N2 + 1
        elif(E==3):
            N3 = N3 + 1
        elif(E==4):
            N4 = N4 + 1
        elif(E==5):
            N5 = N5 + 1
        else:
            N6 = N6 + 1
    P1 = round(N1/N[i],7)
    P2 = round(N2/N[i],7)
    P3 = round(N3/N[i],7)
    P4 = round(N4/N[i],7)
    P5 = round(N5/N[i],7)
    P6 = round(N6/N[i],7)
    FF.write("<tr>")
    FF.write("<td bgcolor=#AFEEEE>"  + str(N[i]) + "</td>")
    FF.write("<td bgcolor=#FFF8DC>"  + str(P1)   + "</td>")
    FF.write("<td bgcolor=#FFE4E1>"  + str(P2)   + "</td>")
    FF.write("<td bgcolor=#FFF8DC>"  + str(P3)   + "</td>")
    FF.write("<td bgcolor=#FFE4E1>"  + str(P4)   + "</td>")
    FF.write("<td bgcolor=#FFF8DC>"  + str(P5)   + "</td>")
    FF.write("<td bgcolor=#FFE4E1>"  + str(P6)   + "</td>")
    FF.write("</tr>")
    print( AlignRight(str(N[i]),10) + ' ' + AlignRight(str(P1),10) + ' ' + AlignRight(str(P2),10) + ' ' + AlignRight(str(P3),10) + ' ' + AlignRight(str(P4),10) + ' ' + AlignRight(str(P5),10) + ' ' + AlignRight(str(P6),10) )
print("-----------------------------------------------------------------------------")
FF.write("</table>")
FF.write("</body>")
FF.write("</html>")
FF.close()

