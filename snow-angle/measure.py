"""Offline replay from the three original optical files. No automatic download."""
import argparse
import csv
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import product
from pathlib import Path
from order import score, fit

HERE = Path(__file__).resolve().parent
DIGEST = {
    "2012_run2a": "3628cbd9267c0b7951f2d93d0a03be5ed29ea9f22d95e5b24457ae1f42b7b753",
    "2013_run2a": "7c23531c19653199767383f6de1bdf47c709d4f0a4c9bcf5d893e21fee6e924a",
    "2013_run2a_ech2a": "6af4ddb54c07e78df1e98c5268eb196c098b4400b5415037ed02a19fcba65cbe"
}
BANDS = (700,900,1300,1500)
VIEWS = (30,45,60,70)
ANGLES = tuple(range(0,181,30))
ORDERS = ('increasing','decreasing','constant')
CUTOFFS = (1,2,5)


def scan(name,raw):
    assert sha256(raw).hexdigest()==DIGEST[name]
    k = list(DIGEST).index(name)
    start,stop = (700,1540) if k==0 else (500,2780)
    waves = set(range(start,stop+1,20))-{1040,1060,1080}|{1030,1050,1070,1090}
    views = VIEWS+(0,15) if k!=2 else VIEWS+(0,10,20,35,40,50,55,65)
    cells = {}
    for line in raw.decode('ascii').splitlines():
        w,p,v,i,y = line.split()
        key = (F(w)*1000,F(p),F(v))
        assert F(i)==30 and key not in cells
        cells[key] = None if y.lower()=='nan' else F(y)
    assert set(cells)==set(product(waves,ANGLES,views))
    assert sum(y is None for y in cells.values())==(484,1276,1945)[k]
    # Independent decimal and whitespace decoding with no rational conversion.
    check = {}
    for row in csv.reader(StringIO(raw.decode('ascii')),delimiter=' ',skipinitialspace=True):
        w,p,v,i,y = [Decimal(f) for f in row if f]
        assert i==30 and (w*1000,p,v) not in check
        check[w*1000,p,v] = None if y.is_nan() else y
    assert check==cells
    return cells


def bounds(rows,direction,relative):
    r,pairs = score(rows,direction,relative)
    # Validate by interval feasibility and active constraints at the exact boundary.
    trial = fit(rows,direction,relative,r)
    assert trial is not None
    lo,hi = {},{}
    for (p,y),value in zip(rows,trial):
        width = y*r if relative else r
        lo[p],hi[p] = y-width,y+width
        assert lo[p]<=value<=hi[p]
    if direction!='decreasing':
        assert trial==sorted(trial)
    if direction!='increasing':
        assert trial==sorted(trial,reverse=True)
    if r:
        active = []
        for p in ANGLES:
            for q in ANGLES:
                if p>=q:
                    continue
                if ((direction!='decreasing' and lo[p]==hi[q]) or
                        (direction!='increasing' and lo[q]==hi[p])):
                    active.append((p,q))
        assert active and active==pairs
        assert fit(rows,direction,relative,r*F(999999,1000000)) is None
    else:
        assert not pairs
    return r,','.join(f'{p}:{q}' for p,q in pairs) or '-'


def calculate(sources):
    lines = ['sample nm zenith status then absolute pairs relative pairs for increasing decreasing constant']
    for k,name in enumerate(DIGEST,1):
        cells = scan(name,sources[name])
        for w,v in product(BANDS,VIEWS):
            row = [f'S{k}',str(w),str(v)]
            sweep = [(p,cells[w,p,v]) for p in ANGLES]
            missing = [str(p) for p,y in sweep if y is None]
            invalid = [str(p) for p,y in sweep if y is not None and y<=0]
            if missing or invalid:
                status = (['missing_'+','.join(missing)] if missing else [])
                if invalid:
                    status.append('invalid_'+','.join(invalid))
                row.append('/'.join(status))
            else:
                row.append('ok')
                for order in ORDERS:
                    for relative in (False,True):
                        r,witness = bounds(sweep,order,relative)
                        row.extend([str(r),witness])
            lines.append(' '.join(row))
    return '\n'.join(lines)+'\n'


def summarize(text):
    results = {}
    for line in text.splitlines()[1:]:
        sample,nm,view,status,*fields = line.split()
        key = (sample,int(nm),int(view))
        assert key not in results
        if status!='ok':
            assert not fields and status=='missing_0'
            results[key] = None
            continue
        assert len(fields)==12
        limits = []
        for i in range(0,12,2):
            value = F(fields[i])
            assert 0<=value and (i%4==0 or value<1)
            witness = fields[i+1]
            assert (value==0)==(witness=='-')
            if value:
                pairs = [tuple(map(int,s.split(':'))) for s in witness.split(',')]
                assert pairs==sorted(set(pairs))
                assert all(a in ANGLES and b in ANGLES and a<b for a,b in pairs)
            limits.append(value)
        assert limits[4]==max(limits[0],limits[2])
        assert limits[5]==max(limits[1],limits[3])
        results[key] = limits[1]
    assert set(results)==set(product(('S1','S2','S3'),BANDS,VIEWS))
    lines = ['nm sample complete missing above_1pct above_2pct above_5pct']
    for w in BANDS:
        for label in ('S1','S2','S3','all'):
            group = [value for (s,n,v),value in results.items() if n==w and label in (s,'all')]
            a = [r for r in group if r is not None]
            counts = [sum(100*r>cut for r in a) for cut in CUTOFFS]
            lines.append(' '.join(map(str,[w,label,len(a),len(group)-len(a),*counts])))
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,help='Directory containing the three uncompressed scans')
    args = parser.parse_args()
    report = (HERE/'bounds.txt').read_text(encoding='ascii')
    if args.source:
        inputs = {name:(args.source/name).read_bytes() for name in DIGEST}
        assert calculate(inputs)==report
    print(summarize(report),end='')
