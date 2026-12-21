"""Summarize saved bounds. No material or encoder dependencies."""
from collections import Counter
from math import isfinite,sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
MATERIALS = ('analytic','table','neural')
MODES = ('Independent','Commit','Preview','Clear')
TIMES = {'Early':(2,3,8,14),'Late':(2,7,8,14)}
PRIMARY = ('analytic','Commit','Early',8)
EPS = 1e-12


def read(lines):
    archive = {}
    status = None
    for line in lines:
        row = line.split()
        if row[0]=='primary':
            assert len(row)==2 and status is None
            status = row[1]
            continue
        assert len(row)==19
        m,mode,schedule = row[:3]
        t = int(row[3])
        key = m,mode,schedule,t
        assert m in MATERIALS and mode in MODES and schedule in TIMES
        assert t in TIMES[schedule] and key not in archive
        counts = tuple(map(int,row[4:9]))
        values = tuple(map(float,row[9:17]))
        label,marks = row[17:]
        assert len(marks)==221 and not set(marks)-set('.IHUihu')
        codes = Counter(marks.upper())
        assert counts==(221-codes['.'],codes['I'],codes['H'],codes['U'],
                        sum(c.islower() for c in marks))
        k,e,r,p,l,low,high,obs = values
        assert all(map(isfinite,values)) and k<=0 and min(e,r)>=0
        assert abs((k-e+2*sqrt(e*r))/221-p)<=1e-14
        assert l<=p+1e-14 and high<=l+1e-14 and low-1e-14<=obs<=high+1e-14
        if counts[0]==0:
            assert e==r==0 and all(abs(x-k/221)<=1e-14 for x in (p,l,low,high,obs))
        if not counts[4]:
            assert counts[2]==0 and low<=(k-e)/221+1e-14
        order = [x < -EPS for x in (p,l,high)]
        assert order==sorted(order)
        assert label==('none','circle','lengths','pooled')[sum(order)]
        archive[key] = counts,values,label,marks
    assert len(archive)==96 and archive[PRIMARY][2]==status
    return archive


def tables(archive):
    for schedule in TIMES:
        yield f'| {schedule} material | Rule | Pooled | Lengths | Circle | Observed | Local improvements certified |'
        yield '|---|---|---:|---:|---:|---:|---:|'
        for m in MATERIALS:
            for mode in MODES:
                counts,v,_,_ = archive[m,mode,schedule,8]
                scores = [f'{v[i]*1e6:.5g}' for i in (3,4,6,7)]
                yield '| '+' | '.join([m,mode,*scores,f'{counts[1]}/{counts[0]}'])+' |'
        yield ''


if __name__=='__main__':
    print(*tables(read((HERE/'circle.txt').read_text().splitlines())),sep='\n')
