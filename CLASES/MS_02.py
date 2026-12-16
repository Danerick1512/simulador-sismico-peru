#==================================================
def PrintRandom(X):
	for i in range(len(X)):
		print(X[i],' ',end='')
#==================================================
def CreateRandom1(N,X0,A,M):  # X(n+1) = A(Xn) mod M
    i = 0
    while i<N:
       if i==0:
          X.append(X0)
       else:
          X.append( (A*X[i-1])%M)
       i = i + 1
#==================================================
X = []
CreateRandom1(100,18,27,20)
PrintRandom(X)
