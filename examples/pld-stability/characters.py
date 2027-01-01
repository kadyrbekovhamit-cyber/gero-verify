"""Independent Fourier calculation on Z/4 x Z/4. No eigensolver."""
from itertools import product,combinations
from collections import Counter
from math import sqrt
V=list(product(range(4),repeat=2))
rook={(i,0) for i in (1,2,3)}|{(0,i) for i in (1,2,3)}
shr=(rook-{(0,2),(2,0)})|{(1,1),(3,3)}
independent=shr|{(1,3),(3,1)}
def report(steps):
    # Evaluate the unnormalized character (-1)^k, i^k via integer pairs.
    def chi(p,x):
        k=(p[0]*x[0]+p[1]*x[1])%4
        return ((1,0,-1,0)[k],(0,1,0,-1)[k])
    def lap(p):
        assert sum(chi(p,x)[1] for x in steps)==0
        return len(steps)-sum(chi(p,x)[0] for x in steps)
    counts=Counter(lap(p) for p in V)
    for x in V:
        diag=Counter()
        for p in V:
            a,b=chi(p,x)
            diag[lap(p)]+=a*a+b*b
        assert diag==counts # squared projection numerator with denominator 16
    k4=sum(all(((a-c)%4,(b-d)%4) in steps for (a,b),(c,d) in combinations(S,2))
           for S in combinations(V,4))
    print('degree',len(steps),'spectrum',sorted(counts.items()),'K4',k4,
          'once',sum(sqrt(k)/4 for k in counts.values()),
          'repeated',sum(k*sqrt(k)/4 for k in counts.values()))
    return counts,k4
s,ks=report(shr)
r,kr=report(rook)
assert s==r=={0:1,4:6,8:9} and (ks,kr)==(0,8)
# Diagnostic only. Independent diagonal signs would change the degree.
assert report(independent)[0]!=s
