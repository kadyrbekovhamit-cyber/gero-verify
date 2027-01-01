"""Direct check of both equivalence relations, then exact Stirling counts."""
from itertools import combinations, product
from math import comb, factorial

def direct(n):
    seen = set()
    patterns = set()
    pairs = tuple(combinations(range(n), 2))
    for phi in product(range(4), repeat=n):
        # With equal node weights and zero loops, the equality partition
        # plus adjacency characterizes the labelled induced image.
        equality = bytes(phi[i] == phi[j] for i,j in pairs)
        edges = bytes(abs(phi[i]-phi[j]) == 1 for i,j in pairs)
        seen.add((equality, edges))
        patterns.add(edges)
    return len(seen), len(patterns)

def stirling(n,k):
    return sum((-1)**(k-j)*comb(k,j)*j**n for j in range(k+1))//factorial(k)

def counts(n):
    a,b,c = [stirling(n,k) for k in (2,3,4)]
    classes, rank = 1+2*a+6*b+12*c, 1+a+3*b+12*c
    assert 2*(classes-rank)==3**n-2*2**n+1
    return classes,rank

if __name__=='__main__':
    for n in [*range(1,9),10,20]:
        cl,rk=counts(n)
        if n<=8: assert direct(n)==(cl,rk)
        print(n,cl,rk,cl-rk,'direct + formula' if n<=8 else 'formula only')
