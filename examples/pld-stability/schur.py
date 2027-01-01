"""Second calculation. No imports from check.py. Unit weights, edge order 01 02 12 03 13 23."""
import numpy as np
from math import pi,sqrt
D=np.array([[-1.,-1,0],[1,0,-1],[0,1,1],[0,0,0]])
# Final complex A has one extra edge, B has three
A=np.array([[1.],[-1],[1],[0]])
B=np.array([[1.,0,0],[0,1,0],[0,0,1],[-1,-1,0],[1,0,-1],[0,1,1]])
V=np.array([[-1.,-1,0,-1,0,0],[1,0,-1,0,-1,0],[0,1,1,0,0,-1],[0,0,0,1,1,1]])
assert 3-np.linalg.matrix_rank(D)==1
tr=[]
for F in (A,B):
    boundary=V[:,:len(F)]
    assert np.all(boundary@F==0)
    assert len(F)-np.linalg.matrix_rank(boundary)-np.linalg.matrix_rank(F)==0
    H=F@F.T
    L=D.T@D+H[:3,:3]-H[:3,3:]@np.linalg.pinv(H[3:,3:])@H[3:,:3]
    eig=np.linalg.eigvalsh(L)
    tr.append(eig.sum())
    print('eigenvalues',eig,'trace',eig.sum())
# Integrate the Gaussian over a square independently of erf.
x,w=np.polynomial.legendre.leggauss(48)
mass=np.sum(np.outer(w,w)*np.exp(-.5*(x[:,None]**2+x[None,:]**2)))/(2*pi)
pixel=mass*np.abs(tr[0]-tr[1])/4
assert np.allclose(tr,[9,7]) and abs(pixel-0.2330324713371961)<1e-13
print('pixel difference',pixel)
upper=max(tr)/10000*(5+sqrt(10/pi))*abs(tr[0]-tr[1])/10000
assert pixel/10000 > upper
print('scaled pixel',pixel/10000,'augmented upper bound',upper,'ratio at least',pixel/10000/upper)
