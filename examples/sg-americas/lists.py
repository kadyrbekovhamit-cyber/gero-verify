"""Pair contiguous records from each official list. No prefix matching."""
from pathlib import Path
import re
import json
import hashlib
import sys

CODE = re.compile(r'(?m)^[ \t]*([A-Z0-9]{6})[ \t]+([A-Z0-9]{2})[ \t]+([0-9])[ \t]*(?=[*\n]|$)')


def triples(pages):
    stream = []
    for page_no, text in enumerate(pages, 1):
        hits = list(CODE.finditer(text))
        for i, hit in enumerate(hits):
            end = hits[i+1].start() if i+1 < len(hits) else len(text)
            desc = ' '.join(text[hit.end():end].split())
            stream.append((''.join(hit.groups()), desc, page_no))
    result = {}
    ambiguous = set()
    for i, (stock, desc, pg) in enumerate(stream[:-2]):
        if not desc.startswith('*') or 'DELETED' in desc:
            continue
        call, cd, cp = stream[i+1]
        put, pd, pp = stream[i+2]
        if ' CALL' not in cd or ' PUT' not in pd or 'DELETED' in cd+pd:
            continue
        issuer = cd.split(' CALL')[0]
        if issuer != pd.split(' PUT')[0] or not desc.lstrip('* ').startswith(issuer+' '):
            continue
        if len({stock, call, put}) != 3:
            continue
        for code, side, p in [(call, 'Call', cp), (put, 'Put', pp)]:
            if code in result:
                ambiguous.add(code)
            result[code] = [stock, side, pg, p]
    return {c: v for c, v in result.items() if c not in ambiguous}


if __name__ == '__main__':
    import fitz
    folder = Path(sys.argv[1])
    for p in sorted(folder.glob('13flist????q?.pdf')):
        with fitz.open(p) as pdf:
            rows = triples(page.get_text() for page in pdf)
        assert rows['037833900'][:2] == ['037833100', 'Call']
        assert rows['037833950'][:2] == ['037833100', 'Put']
        print(p.name, len(rows), flush=True)
        p.with_suffix('.json').write_text(json.dumps({
            'sha256': hashlib.sha256(p.read_bytes()).hexdigest(), 'options': rows}))
