"""Use the published tables alone to bound the minimum gap. No Hamiltonian code required."""
import hashlib, io, zipfile, csv, sys
from pathlib import Path
from decimal import Decimal as D
import openpyxl

def read(z,name,sheet):
    raw = z.read(f'Source Data/Source Data - {name}.xlsx')
    w = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    rows = list(w[sheet].values)
    w.close()
    return rows

def main():
    f = Path('41467_2026_76498_MOESM5_ESM.zip')
    assert hashlib.sha256(f.read_bytes()).hexdigest() == '527f62170c818c3dee34a486ebed7c8e30b425cdddb3590ecfe0f5a1409fd30d'
    report = csv.writer(sys.stdout,lineterminator='\n')
    report.writerow(['angle','panel','row','band9','band10','path_min_meV','suppl_11b_row','SOC_only_meV','excess_over_path_meV'])
    with zipfile.ZipFile(f) as z:
        table = read(z,'Supplementary Fig11','Supplementary Figure 11b')
        assert table[3][1]=='gap (SOC only) (meV)'
        for angle,panel in [(0,'f'),(15,'i'),(30,'l')]:
            rows = read(z,'Figure 1','Figure 1'+panel)
            assert len(rows)==1423 and rows[3][11:13]==('E band9 (meV)','E band10 (meV)')
            assert f'Phi={angle} deg' in rows[0][0] and 'D=0.5 V/nm' in rows[0][0]
            pairs = [(D(str(r[12]))-D(str(r[11])),i) for i,r in enumerate(rows[4:],5)]
            gap,i=min(pairs)
            value = D(str(table[angle+4][1]))
            assert table[angle+4][0]==angle
            report.writerow([angle,panel,i,*rows[i-1][11:13],gap,angle+5,value,value-gap])

if __name__=='__main__':
    main()
