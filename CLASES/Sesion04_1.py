#=================================================
#=================================================
def Duplicado(X,E):
    i = 0
    L = len(X)
    SW = False 
    while ((i <= L-1) and (SW == False)):
        if (X[i] == E):
            SW = True
        i+=1
    return SW
#=================================================
def ImprimirVector(X,X0,A,M):
    print(str(X0) + "\t" + str(A) + "\t" + str(M) + " ==> ",end='' )
    for i in range(len(X)):
        print (X[i],' ',end='')
    print()
#=================================================
def ImprimirHTML1(V, FILE, title):
    FF = open(FILE, "w")
    FF.write(f"""
        <html>
        <h1>{title}</h1>
        <hr>
        <table cellpadding=7 cellspacing=0  border=1 zbgcolor=#c0c0c0>
        <tr bgcolor=#C0C0C0>
        <td>X0</td>
        <td>A</td>
        <td>Lista</td>
        </tr>""")

    for  i in range(len(V)):
        FF.write(f"""
        <tr>
        <td bgcolor=#FFFF00>{V[i][0]}</td>
        <td bgcolor=#FF00FF>{V[i][1]}</td>
        <td bgcolor=#00FFFF>{V[i][2]}</td>
        </tr>""")
    FF.write("""</table>
        </html>""")
    FF.close()

def ImprimirHTML2(V, FILE, title):
    FF = open(FILE, "w")
    FF.write(f"""
        <html>
        <h1>{title}</h1>
        <hr>
        <table cellpadding=7 cellspacing=0  border=1 zbgcolor=#c0c0c0>
        <tr bgcolor=#C0C0C0>
        <td>X0</td>
        <td>A</td>
        <td>C</td>
        <td>Lista</td>
        </tr>""")

    for  i in range(len(V)):
        FF.write(f"""
        <tr>
        <td bgcolor=#FFFF00>{V[i][0]}</td>
        <td bgcolor=#FF00FF>{V[i][1]}</td>
        <td bgcolor=#00FFFF>{V[i][2]}</td>
        <td bgcolor=#F0F0F0>{V[i][3]}</td>
        </tr>""")
    FF.write("""</table>
        </html>""")
    FF.close()
#=================================================
def MetodoCongruencialMixto(M):
    V = []
    print("X0\tA\tM\tLista")
    print("----------------------------------------------------")
    for X0 in range(4*M):
        for A in range(4*M):
            for C in range(4*M):
                X = [X0]
                Hk = True
                i = 0
                while i<=M-1 and Hk==True:
                    E = (A*X[i]+C) % M
                    #X.append(E)
                    if Duplicado(X,E):
                       #print()
                       Hk = False
                    else: 
                       X.append(E)
                    i = i + 1
                #ImprimirVector(X,X0,A,M)
                k=0
                P=-1
                while(k<len(V) and P==-1):
                    if(V[k][3]==X): 
                        P=k
                    k+=1
                if (P==-1):
                    Z=[[X0], [A], [C], X]
                    V.append(Z)
                else:
                    V[P][0].append(X0)
                    V[P][1].append(A)
                    V[P][2].append(C)
    print("***********************************")
    for i in range(len(V)):
            print(V[i][0],"\t",V[i][1], "\t", V[i][2], "\t", V[i][3])
    return V

#=================================================

def MetodoCongruencialMultiplicativo(M):
    V = []
    print("X0\tA\tM\tLista")
    print("----------------------------------------------------")
    for X0 in range(10*M):
        for A in range(10*M):
            X = [X0]
            Hk = True
            i = 0
            while i<=M-1 and Hk==True:
                E = (A*X[i]) % M
                #X.append(E)
                if Duplicado(X,E):
                   #print()
                   Hk = False
                else: 
                   X.append(E)
                i = i + 1
            #ImprimirVector(X,X0,A,M)
            k=0
            P=-1
            while(k<len(V) and P==-1):
                if(V[k][2]==X): 
                    P=k
                k+=1
            if (P==-1):
                Z=[[X0], [A], X]
                V.append(Z)
            else:
                V[P][0].append(X0)
                V[P][1].append(A)
    print("***********************************")
    for i in range(len(V)):
            print(V[i][0],"\t",V[i][1], "\t", V[i][2])
    return V

    print("----------------------------------------------------")
#=================================================
# M O D U L O   P R I N C I P A L
#=================================================
print("METODO CONGRUENCIAL MULTIPLICATIVO")
print("==================================")
print("       Xn = A.Xn-1 mod M")
print("==================================")
#V = MetodoCongruencialMultiplicativo(32)
#ImprimirHTML1(V,"index.html", "Metodo Congruencial Multiplicativo")
V = MetodoCongruencialMixto(7)
ImprimirHTML2(V,"index.html", "Metodo Congruencial Mixto")