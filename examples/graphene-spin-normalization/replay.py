"""Run from a folder containing both original ZIPs. Python >=3.10 + numpy + openpyxl.
Loads the numerical routines of an exact, digest-checked copy of the published Python source.
Review that source before use. No downloads, plotting or project-wide installs.
"""
import ast, csv, hashlib, io, os, sys, zipfile
from pathlib import Path
for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
    os.environ[key] = '1'
import numpy as np
import openpyxl

def member(number, checksum, name):
    z = Path(f"41467_2026_76498_MOESM{number}_ESM.zip")
    if hashlib.sha256(z.read_bytes()).hexdigest() != checksum:
        raise ValueError(f'Different archive {z}')
    with zipfile.ZipFile(z) as pack:
        return pack.read(name)

def model_class():
    src = member(3, '01de0399ef035f43235bcff3a837777bc119cd6ed548a2a404432a8e4b1a87d6',
                 'Supplementary Software/WSe2_cTDBG/WTDBG_Final.py')
    module = ast.parse(src)
    # Skip the plotting import and the demonstration launched under __main__.
    module.body = [node for node in module.body if node.lineno < 1412 and node.lineno != 92]
    scope = {}
    exec(compile(module, 'WTDBG_Final.py', 'exec'), scope)
    return scope['TDBGModel']

def workbook():
    b = member(5, '527f62170c818c3dee34a486ebed7c8e30b425cdddb3590ecfe0f5a1409fd30d',
               'Source Data/Source Data - Figure 1.xlsx')
    return openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True)

def model(cls,angle,field,scale):
    return cls(theta=.9, phi=0., epsilon=.0005, D=field, cut=6, theta_wg_deg=angle,
               lambda_VZ_0=2.*scale, lambda_R_0=.5*scale, lambda_I_0=.01*scale)

def main():
    cls, book = model_class(), workbook()
    out = csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['sheet','row','angle_deg','field_V_nm','scale','first_index','n','matches_4dp',
                  'max_abs_meV','mean_abs_meV','E1066_meV','E1067_meV','gap_meV'])
    for j,letter in enumerate('defghijkl'):
        angle, field = [0,15,30][j//3], [0.,.2,.5][j%3]
        sh = book['Figure 1'+letter]
        values = list(sh.values)
        points = values[4:]
        full = model(cls,angle,field,1.)
        half = model(cls,angle,field,.5)
        path = full._kpath_K_G_M_(res=600,end='Kp')[0]
        assert len(path)==len(points)==1419
        assert np.max(abs(np.asarray(path)-np.array([p[1:3] for p in points])))<5.1e-9
        n = (len(values[3])-3)//2
        assert values[3][3+n-1]==f'E band{n} (meV)'
        for pos in [0,299,599,1118,1418]+([69] if letter=='f' else []):
            obs = np.array(points[pos][3:3+n])
            for scale,calc in [(1,full),(.5,half)]:
                h = calc.gen_ham(*path[pos],xi=1)
                assert h.shape == (2136,2136)
                vals = np.linalg.eigvalsh(h)
                if pos==0 and scale==1:
                    # Identify the contiguous band window once at K, then freeze for both scales.
                    first = min(range(1048,1069),key=lambda k:max(abs(vals[k:k+n]-obs)))
                err = abs(vals[first:first+n]-obs)
                out.writerow([letter,5+pos,angle,field,scale,first,n,int(sum(err<=.00005)),
                              f'{max(err):.9f}',f'{np.mean(err):.9f}',f'{vals[1066]:.9f}',
                              f'{vals[1067]:.9f}',f'{vals[1067]-vals[1066]:.9f}'])
                sys.stdout.flush()
    book.close()

if __name__ == '__main__':
    main()
