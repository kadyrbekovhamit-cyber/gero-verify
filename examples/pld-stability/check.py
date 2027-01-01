"""Independent check of the four-vertex example. Standard library only."""
from fractions import Fraction as F
from itertools import combinations
from math import erf, sqrt, pi

def faces(simplices,k):
    return sorted({a for s in simplices for a in combinations(s,k+1)})

def boundary(rows,cols):
    return [[sum((-1)**j for j in range(len(s)) if s[:j]+s[j+1:]==r)
             for s in cols] for r in rows]

def reduce_rows(A):
    a=[list(map(F,r)) for r in A]
    piv=[]
    for j in range(len(a[0])):
        k=len(piv)
        i=next((i for i in range(k,len(a)) if a[i][j]),None)
        if i is None: continue
        a[k],a[i]=a[i],a[k]
        a[k]=[v/a[k][j] for v in a[k]]
        for i in range(len(a)):
            if i!=k:
                a[i]=[x-a[i][j]*y for x,y in zip(a[i],a[k])]
        piv.append(j)
    return a,piv

def betti1(s):
    v,e,t=(faces(s,i) for i in range(3))
    return len(e)-len(reduce_rows(boundary(v,e))[1])-len(reduce_rows(boundary(e,t))[1])

K=['01','02','12','3']
E=faces(K,1)
D=boundary(faces(K,0),E)
assert betti1(K)==1
def trace(L):
    assert betti1(L)==0 and set(E)<=set(faces(L,1))
    T=faces(L,2)
    outer=sorted(set(faces(L,1))-set(E))
    r,p=reduce_rows(boundary(outer,T))
    free,=set(range(len(T)))-set(p)
    c=[F(j==free) for j in range(len(T))]
    for i,j in enumerate(p): c[j]=-r[i][free]
    def apply(rows): return [sum(x*y for x,y in zip(row,c)) for row in boundary(rows,T)]
    assert not any(apply(outer))
    v=apply(E)
    gram=sum(x*x for x in c)
    A=[[sum(row[i]*row[j] for row in D)+v[i]*v[j]/gram
        for j in range(3)] for i in range(3)]
    tr=sum(A[i][i] for i in range(3))
    print(L,'Betti1: 1 -> 0, Gram:',gram,'trace:',tr)
    print(*[' '.join(map(str,row)) for row in A],sep='\n')
    return tr

a,b=map(trace,(['012','03'],['013','023','123']))
assert (a,b)==(9,7)
def s(t): return min(10,max(0,t))/10000
m=max(s(a),s(b))
delta=abs(s(a)-s(b))
assert delta==F(1,5000) and 7*m*delta < delta/24
mass=erf(1/sqrt(2))**2
lhs=mass*float(delta)/4
rhs=float(m*delta)*(5+sqrt(10/pi))
print('Trace, pixel gap:',mass*float(a-b)/4,'Eq. (2) RHS: 0')
print('Scaled, pixel gap:',lhs,'augmented RHS upper bound:',rhs)
assert lhs>rhs>0
