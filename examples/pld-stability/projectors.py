"""Appendix B.2 and C.2. Integer certificates, no eigenvalue tolerance."""
from itertools import product
from math import sqrt
n=16
V=list(product(range(4),repeat=2))
I=range(n)
def adjacent(a,b,rook):
    x,y=((i-j)%4 for i,j in zip(a,b))
    if rook: return (x==0)!=(y==0)
    return (x,y) in {(0,1),(0,3),(1,0),(3,0),(1,1),(3,3)}
def mat(f): return [[f(i,j) for j in I] for i in I]
def mult(M,N): return mat(lambda i,j:sum(M[i][k]*N[k][j] for k in I))
def scale(c,M):return mat(lambda i,j:c*M[i][j])
for rook in [False,True]:
    A=mat(lambda i,j:int(adjacent(V[i],V[j],rook)))
    assert all(sum(row)==6 for row in A)
    assert mult(A,A)==mat(lambda i,j:4*(i==j)+2)
    L=mat(lambda i,j:6*(i==j)-A[i][j])
    # 16 times each spectral projector, exact integer entries
    T=[mat(lambda i,j:1), mat(lambda i,j:8*(i==j)+4*A[i][j]-2),
       mat(lambda i,j:8*(i==j)-4*A[i][j]+1)]
    assert mat(lambda i,j:sum(P[i][j] for P in T))==mat(lambda i,j:16*(i==j))
    for k,(lam,d,P) in enumerate(zip([0,4,8],[1,6,9],T)):
        assert mult(L,P)==scale(lam,P)
        assert mult(P,P)==scale(16,P)
        assert all(P[i][j]==P[j][i] for i in I for j in I)
        assert all(P[i][i]==d for i in I)
        assert all(sum(P[i][j]**2 for i in I)==16*d for j in I)
    print('rook' if rook else 'Shrikhande', 'all 16 vertices, sum once',sum(sqrt(d)/4 for d in [1,6,9]),
          'with multiplicity',sum(d*sqrt(d)/4 for d in [1,6,9]))
