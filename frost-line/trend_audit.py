"""Independent replay from scaled integers with a per-rotation maximum."""
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from math import inf,lcm
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def integer(x,scale):
    result = x*scale
    assert result.denominator==1
    return int(result)


def limits(t,intervals):
    # Use the same scale for the reflectance and temperature coordinates.
    flags = [int(t[i]>t[i-1]) for i in range(1,len(t))]
    n = len(flags)
    order = sorted(range(1,len(t)),key=t.__getitem__)
    ratios = []
    for j,i in enumerate(order):
        for k in order[:j]:
            a = intervals[i]
            b = intervals[k]
            gap = max([0]+[max(l,r)-min(u,s) for (l,u),(r,s) in zip(a,b)])
            if gap:
                ratios.append((i-1,k-1,gap,t[i]-t[k]))
    answers = []
    for shift in range(-1,n):
        top,bottom = 0,1
        for i,k,g,d in ratios:
            if shift>=0 and flags[(i-shift)%n]!=flags[(k-shift)%n]:
                continue
            if g*bottom>top*d:
                top,bottom = g,d
        answers.append(F(top,bottom) if bottom else inf)
    null = sorted(answers[2:]+[answers[1]])
    lower = null.index(answers[1])
    upper = null[::-1].index(answers[1])
    return n-sum(flags),sum(flags),answers[0],answers[1],lower,n-lower-upper-1,upper


def replay(source):
    print('file allowance nonrise rise temperature flagged below equal above')
    index = (HERE/'floors.txt').read_text().splitlines()[1:]
    for row in (HERE/'inputs.txt').read_text().splitlines():
        digest,name = row.split()
        raw = (source/name).read_bytes()
        assert sha256(raw).hexdigest()==digest
        lines = raw.decode('latin1').splitlines()
        cols = lines[0].split()
        positions = [cols.index(k) for k in ['#time[s]','#temperatures[°C]']+
                     [s+c for c in ('blue','green','red') for s in ('#R','#stdvR')]]
        obs = [[F(Decimal(line.split()[p])) for p in positions] for line in lines[1:]]
        assert all(a[0]<b[0] for a,b in zip(obs,obs[1:]))
        first, = [F(int(r.split()[3]),1048576) for r in index if r.startswith(name+' floor ')]
        scale = lcm(50,1048576,*(x.denominator for row in obs for x in row))
        rows = [[integer(x,scale) for x in obsrow] for obsrow in obs]
        for tag,floor in [('common',F(1,50)),('first',first)]:
            e = integer(floor,scale)
            intervals = [[(v-max(e,s),v+max(e,s)) for v,s in zip(r[2::2],r[3::2])] for r in rows]
            print(name,tag,*limits([r[1] for r in rows],intervals))


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit('Enable assertions and supply the six version 1 files')
    replay(Path(sys.argv[1]))
