"""Recompute omission counts using integer intervals and critical predecessor sets."""
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from math import lcm
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def direct(t,rows):
    # Enumerate ordered lower-versus-upper constraints rather than interval distances.
    maximum = 0
    tight = set()
    for i in range(1,len(t)):
        for j in range(1,len(t)):
            gap = max(lower-upper for (lower,_),(_,upper) in zip(rows[i],rows[j]))
            if gap<=0:
                continue
            value = F(gap,abs(t[i]-t[j])) if t[i]!=t[j] else float('inf')
            if value>maximum:
                maximum,tight = value,set()
            if value==maximum:
                tight.add(tuple(sorted((i,j))))
    candidates = set(range(1,len(t)-1))
    if not maximum:
        return (len(candidates),)*3,()
    rise = {i for i in range(1,len(t)) if t[i]>t[i-1]}
    def equal(i,j):
        return (i in rise)==(j in rise)
    retained,saved,updated = set(),set(),set()
    initial = False
    best = None
    for i,j in tight:
        surviving = candidates-{i,j}
        retained.update(surviving)
        changed = set()
        for h in (i,j):
            if h-1 in surviving and ((t[h]>t[h-2])!=(h in rise)):
                changed.add(h-1)
        if equal(i,j):
            initial = True
            saved.update(surviving)
            updated.update(surviving-changed)
        else:
            updated.update(changed)
            # Closest predecessor yielding the opposite flag, while preserving both visits.
            for h,first in [(i,0),(j,i)]:
                for p in range(h-2,first-1,-1):
                    if (t[h]>t[p])!=(h in rise):
                        proposal = (h-p-1,p+1)
                        if best is None or proposal<best:
                            best = proposal
                        break
    indices = None if best is None else tuple(range(best[1],sum(best)))
    return (len(retained),len(updated),len(saved)),() if initial else indices


def read(path,digest):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest()==digest
    header,*records = raw.decode('latin1').splitlines()
    cols = header.split()
    selected = [cols.index('#temperatures[°C]')]+[cols.index(s+c)
                for c in ['blue','green','red'] for s in ['#R','#stdvR']]
    values = [[F(Decimal(row.split()[index])) for index in selected] for row in records]
    scale = lcm(50,2**20,*(v.denominator for row in values for v in row))
    return scale,[[int(scale*v) for v in row] for row in values]


def verify(source):
    index = (HERE/'floors.txt').read_text().splitlines()
    stored = iter((HERE/'skip.txt').read_text().splitlines()[1:])
    for line in (HERE/'inputs.txt').read_text().splitlines():
        digest,name = line.split()
        scale,v = read(source/name,digest)
        first, = [int(row.split()[3]) for row in index if row.startswith(name+' floor ')]
        for tag,floor in [('common',scale//50),('first',first*(scale//2**20))]:
            rows = [[(x-max(s,floor),x+max(s,floor)) for x,s in zip(r[1::2],r[2::2])] for r in v]
            counts,indices = direct([r[0] for r in v],rows)
            record = next(stored).split()
            assert record[:3]==[name,tag,str(len(v)-2)]
            assert tuple(map(int,record[3:6]))==counts
            if indices is None:
                assert record[6:]==['unreachable','-','-','-']
            elif not indices:
                assert record[6:]==['0','0','0','-']
            else:
                assert record[6:9]==[str(len(indices)),'1',str(len(indices))]
                assert tuple(map(int,record[9].split(',')))==indices
    assert next(stored,None) is None
    print('PASS separate integer replay of all counts and minimum omissions')


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit('Enable assertions and supply the six version 1 files')
    verify(Path(sys.argv[1]))
