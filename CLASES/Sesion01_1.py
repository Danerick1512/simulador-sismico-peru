import numpy  as np
import random as rdm

#========================================================
def f(x):
    return np.sin(x)/x
#========================================================
def Random(X,Y,a,b,c,d):
    Sw = True
    while (Sw==True):
        x = round(rdm.random()*(b-a),4);
        y = round(rdm.random()*(d-c),4);
        Sw = False
        i = 0
        while (i<len(X)) and (Sw==False):
           if (X[i]==x) and (Y[i]==y):
              Sw = True
           i = i + 1
    return x,y
#========================================================
#========================================================
#========================================================
def Aproximacion2(N):
    S = 0
    i = 0
    while i<N:
       x,y = Random(X,Y,A,B,0,1)
       S = S + f(x)
       i = i + 1
    print('----------------------------------------------')
    print('APROXIMACION 2: Parametro N =',N,'\tEl Area es:  ',(B-A)*(S/N))
#========================================================
def Aproximacion1(N): #MONTECARLO y LEY DE LOs GRANDES NUMEROS
    T = 0
    i = 0
    while i<N:
       x,y = Random(X,Y,A,B,0,1)
       X.append(x)
       Y.append(y)
       i = i + 1
       #print(x, y)
       if(y<=f(x)):
          T = T + 1
       #print(i,':  ','(' + str(x) + ',' + str(y) + ')')
    print('----------------------------------------------')
    print('APROXIMACION 1: Parametro N =',N,'\tEl Area es:  ',(T/N)*R)
#========================================================
X = []
Y = []
A = 0
B = np.pi
R = (B-A)*1
Aproximacion1(10000)
Aproximacion2(10000)


