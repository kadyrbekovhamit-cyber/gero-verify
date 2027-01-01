"""Offline audit of archived PNAS S3 tables. Requires openpyxl. Usage: python audit.py DIR"""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import mean
import csv
import sys
from openpyxl import load_workbook

VERSIONS = {
    'original': ('pnas.2511585122.sd03-original-v1.xlsx', '68b4c7e3cb4d954520a3e6fb48f64e721c41192ca8fc52177c1a2deb0c85cfb8'),
    'corrected': ('pnas.2511585122.sd03.xlsx', '4a4f700e657c7451d8c59c22b202fc1c9ea03e3246b06a90270e9fafd43d59a8')
}
PAIR = {'Co1010','Co1011'}

def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'File differs from reference snapshot: {path}')
    book = load_workbook(path, read_only=True, data_only=True)
    rows = book['Supplementary Data 3'].values
    header = next(rows)
    names = ['Core ID', 'Sediment depth  (cm)', 'Age kyr BP', 'OCMAR (gC m-2 yr-1)']
    indices = [header.index(n) for n in names]
    result = []
    for line, row in enumerate(rows, 2):
        core, depth, age, rate = [row[k] for k in indices]
        if age is not None and rate is not None:
            result.append((core, depth, age, rate, line))
    book.close()
    return result

def describe(rows, lo, hi):
    cores = defaultdict(list)
    for c, _, age, rate, _ in rows:
        if lo <= age < hi:
            cores[c].append(rate)
    selected = [v for c, values in cores.items() if c in PAIR for v in values]
    other = [v for c, values in cores.items() if c not in PAIR for v in values]
    total = sum(selected) + sum(other)
    equal = sum(mean(v) for c,v in cores.items() if c in PAIR)/sum(map(mean,cores.values()))
    return (len(cores), len(selected)+len(other), len(selected), round(sum(selected),6), round(total,6),
            round(100*sum(selected)/total,4), round(100*equal,4), round(mean(selected+other),5),
            round(mean(other),5) if other else None)

def pair_rows(old, new):
    # Exact depth up to workbook floating-point noise. Reject ambiguous matches in either direction.
    def matches(table, row):
        return [x for x in table if x[0]==row[0] and abs(x[1]-row[1])<=1e-6]
    for r in new:
        candidates = matches(old, r)
        if len(candidates)==1 and len(matches(new,candidates[0]))==1:
            yield candidates[0], r

def check_formula(folder):
    old_path, new_path = [folder/name for name,_ in VERSIONS.values()]
    book = load_workbook(old_path, read_only=True)
    ws = book['Supplementary Data 3']
    header = next(ws.values)
    assert header[2:4] == ('SR (cm yr-1)', 'Age kyr BP')
    bounds = dict(min_row=1608, max_row=1614, max_col=4, values_only=True)
    rows = list(ws.iter_rows(**bounds))
    assert [r[1] for r in rows] == [2,10,20,30,40,50,60]
    for i, (core, _, sr, formula) in enumerate(rows,1608):
        assert core == 'PS69/283-6' and sr == 0.0049 and formula == f'=C{i}/1000'
    book.close()
    book = load_workbook(old_path, read_only=True, data_only=True)
    cached = book['Supplementary Data 3'].iter_rows(**bounds)
    assert all(abs(r[3] - 0.0000049) < 1e-15 for r in cached)
    book.close()
    book = load_workbook(new_path, read_only=True)
    assert not any('283' in str(r[0]) for r in book['Supplementary Data 3'].values)
    book.close()


def main(folder):
    old, new = [read(folder/name,h) for name,h in VERSIONS.values()]
    check_formula(folder)
    assert (len(old),len(new))==(1993,1924)
    assert describe(old,11,12)[:6] == (44,80,1,0.908048,38.914399,2.3335)
    assert describe(new,11,12)[:6] == (29,83,37,285.1,302.7,94.1857)
    pairs = list(pair_rows(old,new))
    hits = [(a,b) for a,b in pairs if b[0] in PAIR and 11<=b[2]<12]
    assert (len(pairs),len(hits)) == (1057,37)
    assert all(8.51<a[2]<9.23 for a,b in hits)
    # Include rows without a rate when testing uniqueness of the 37 focal depths.
    for name,_ in VERSIONS.values():
        book = load_workbook(folder/name, read_only=True, data_only=True)
        depths = [(c,d) for c,d in book.active.iter_rows(min_row=2, max_col=2, values_only=True)
                  if c in PAIR and d is not None]
        assert all(sum(c==r[0] and abs(d-r[1])<=1e-6 for c,d in depths)==1 for _,r in hits)
        book.close()
    out = csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['ages','rates','sample','lo_incl','hi_excl','cores','rows','pair_rows','pair_sum',
                  'all_sum','pair_pct','equal_core_pct','row_mean','mean_without_pair'])
    for label, rows in zip(VERSIONS,[old,new]):
        for lo,hi in [(11,12),(10.7,11.7),(11,11.7),(10,12),(11.5,12),(0,1)]:
            out.writerow([label,label,'full',lo,hi,*describe(rows,lo,hi)])
    for k in range(110,120):
        out.writerow(['corrected','corrected','full',k/10,(k+1)/10,*describe(new,k/10,(k+1)/10)])
    for i,age in enumerate(VERSIONS):
        for j,rate in enumerate(VERSIONS):
            rows = [(p[0][0],p[0][1],p[i][2],p[j][3],p[0][4]) for p in pairs]
            out.writerow([age,rate,'paired',11,12,*describe(rows,11,12)])
    print("core,original_row,corrected_row,original_age_kyr,corrected_age_kyr", file=sys.stderr)
    for a,b in hits:
        print(f'{a[0]},{a[4]},{b[4]},{a[2]:.8f},{b[2]}',file=sys.stderr)

if __name__=='__main__':
    main(Path(sys.argv[1]))
