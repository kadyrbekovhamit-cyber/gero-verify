"""Vary one parameter at a time at the first row of Figure 1f. Check two more alternatives at 30 degrees."""
from replay import model_class,workbook
import numpy as np
import sys,csv
cls=model_class()
w=workbook()
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow(['sheet','row','VZ','R','KM','matches_4dp','max_abs_meV','gap_meV'])
for label,i,angle,options in [
    ('f',5,0,[(2,.5,.01),(2,.5,0),(1,.5,.01),(2,.25,.01),(2,.5,.005),(1,.25,.005)]),
    ('l',1410,30,[(2,.5,0),(1,.25,0)])]:
    obs=np.array(next(w['Figure 1'+label].iter_rows(min_row=i,max_row=i,values_only=True))[3:21])
    for v,r,k in options:
        m=cls(theta=.9,phi=0.,epsilon=.0005,D=.5,theta_wg_deg=angle,cut=6,
              lambda_VZ_0=v,lambda_R_0=r,lambda_I_0=k)
        pt=m._kpath_K_G_M_(res=600,end='Kp')[0][i-5]
        vals=np.linalg.eigvalsh(m.gen_ham(*pt,xi=1))
        err=abs(vals[1058:1076]-obs)
        out.writerow([label,i,v,r,k,int(sum(err<=.00005)),f'{max(err):.9f}',f'{vals[1067]-vals[1066]:.9f}'])
w.close()
