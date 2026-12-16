import numpy  as np
import random as rdm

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
X = []
Y = []
A = 0
B = np.pi/2  #B = np.pi
R = (B-A)*1
N = 30000
T = 0
i = 0
while i<N:
   x,y = Random(X,Y,A,B,0,1)
   X.append(x)
   Y.append(y)
   i = i + 1
   if(y<=np.cos(x)):  #np.sin(x)/X
      T = T + 1
   #print(i,':  ','(' + str(x) + ',' + str(y) + ')')
print('Parametro N =',N,'\tEl Area es:  ',(T/N)*R)
