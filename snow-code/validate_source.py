"""Review measured source in memory. No source rows written."""
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
from itertools import combinations
import argparse
from study import calculate,compare,solve,check,encode,direct
from test_elimination import pair
from measure import DIGEST

HERE = Path(__file__).resolve().parent


def half(raw):
    # Decode positive half floats directly as integers times powers of two.
    out = []
    for j in range(0,len(raw),2):
        word = raw[j]+256*raw[j+1]
        e,m = divmod(word,1024)
        assert e<31
        out.append(F((1024 if e else 0)+m)*F(2)**(max(e,1)-25))
    return out


def verify_group(rows,t,record):
    decision,w = solve(rows,t)
    check(rows,t,decision,w)
    if not decision:
        assert record=='excluded'
        return
    for r,s in combinations(rows,2):
        assert pair(r,s,t)
    target = (F(9,10) if 'tight' in record else 1)*t
    trial,cert = solve(rows,target)
    assert trial
    curve,params = check(rows,target,True,cert)
    data,err = encode(rows,curve,params)
    values = half(data)
    q = [0]+values[:5]+[1]
    assert q==sorted(q)
    ratios = []
    for i,r in enumerate(rows):
        for j,y in enumerate(r):
            ratios.append(abs(values[5+2*i]+values[6+2*i]*q[j]-y)/y)
    assert max(ratios)==err==F(record.split()[3])
    assert (err<=t)==record.endswith('pass')


def validate(rows,report):
    lines = report.splitlines()
    assert len(lines)==16
    flat = [x for r in rows for x in r]
    data,e = direct(rows)
    assert len(data)==126 and e==max(abs(x-y)/x for x,y in zip(flat,half(data)))
    assert lines[0]==f'direct 126 {e}'
    for n,pct in enumerate([1,2,5]):
        groups = [rows[:3],rows[3:6],rows[6:],rows]
        for label,group,record in zip(['S1','S2','S3','pool'],groups,lines[1+5*n:5+5*n]):
            tag = f'{pct} {label} '
            assert record.startswith(tag)
            verify_group(group,F(pct,100),record[len(tag):])


def audit(raw):
    report = calculate(raw)
    rows = []
    for name in DIGEST:
        vals = {}
        for row in raw[name].decode('ascii').splitlines():
            w,p,v,i,r = map(Decimal,row.split())
            if w*1000==700 and v in (45,60,70):
                assert i==30 and r.is_finite()
                vals[v,p] = F(r)
        assert len(vals)==21
        rows.extend([[vals[v,p] for p in range(0,181,30)] for v in (45,60,70)])
    assert compare(rows)==report
    validate(rows,report)
    counts = []
    for line in (HERE.parent/'snow-angle'/'bounds.txt').read_text().splitlines()[1:]:
        f = line.split()
        if f[1]=='700' and f[3]=='ok':
            counts.append((F(f[14]),F(f[6])))
    assert len(counts)==9
    for pct,n in zip([1,2,5],[5,10,15]):
        assert [sum(100*r[i]<=pct for r in counts) for i in (0,1)]==list(map(int,report.splitlines()[n].split()[2:4]))
    print(report,end='')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',required=True,type=Path)
    args = parser.parse_args()
    audit({name:(args.source/name).read_bytes() for name in DIGEST})
