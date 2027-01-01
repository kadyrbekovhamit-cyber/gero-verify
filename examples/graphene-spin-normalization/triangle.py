"""Cross-tab check for the 30 degree control. Run next to the two published ZIP archives."""
from replay import member, model_class, model
import numpy as np
import openpyxl,io
from decimal import Decimal as D

def row(book,sheet,r):
    b=member(5,'527f62170c818c3dee34a486ebed7c8e30b425cdddb3590ecfe0f5a1409fd30d',
             'Source Data/Source Data - '+book+'.xlsx')
    w=openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True)
    cells=next(w[sheet].iter_rows(min_row=r,max_row=r,values_only=True))
    w.close()
    return cells

def main():
    a=row('Figure 1','Figure 1l',1410)
    b=row('Figure 2','Figure 2l',1418)
    c=row('Supplementary Fig8','Supplementary Figure 8a',1411)
    d=row('Supplementary Fig11','Supplementary Figure 11b',35)
    assert a[:3]==b[:3] and abs(a[0]-c[0])<=5e-6 and d[0]==30
    for r,i,j in [(a,11,12),(b,11,12),(c,9,11)]:
        difference=D(str(r[j]))-D(str(r[i]))
        print(r[0],r[i],r[j],difference)
        assert difference==D('0.0018')
    print('11b',d[1])
    assert d[1]==.53154
    cls=model_class()
    for scale in [1.,.5]:
        m=model(cls,30,.5,scale)
        k=m._kpath_K_G_M_(res=600,end='Kp')[0][1405]
        assert max(abs(k-np.array(a[1:3])))<5.1e-9
        vals=np.linalg.eigvalsh(m.gen_ham(*k,xi=1))
        print('scale',scale,'gap',vals[1067]-vals[1066])
        if scale==1:
            assert max(abs(vals[1058:1076]-a[3:21]))<.00005

if __name__=='__main__':
    main()
