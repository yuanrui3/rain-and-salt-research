"""Independent double-edge packing check and exact archive validation."""
from fractions import Fraction as F
from itertools import combinations, product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = tuple(product((F(0), F(1,512)), (0,1,8,64)))
EDGES = list(combinations(range(4),2))


def require(ok):
    if not ok:
        raise ValueError('inconsistent four-case score')


def packings():
    # Two copies of each vertex. A multiedge uses one copy of each endpoint.
    possible = [e for e in product(range(3),repeat=6)
                if all(sum(v for v,j in zip(e,EDGES) if i in j)<=2 for i in range(4))]
    return tuple(e for e in possible
                 if not any(e!=p and all(i<=j for i,j in zip(e,p)) for p in possible))


PACK = packings()


def records():
    with (ROOT/'finer.jsonl').open() as fine, (ROOT/'pairs.jsonl').open() as coarse:
        for i in range(512):
            cases = []
            for source in (fine,coarse):
                for _ in range(2):
                    row = json.loads(next(source))
                    require(row[:2] == [i,'train'])
                    x,a,b = map(F,row[4][0])
                    cases.append((x,b-a))
            yield cases


def replay(cases):
    cases = list(cases)
    n = len(cases)
    out = {}
    for r,k in SETTINGS:
        rows = []
        for observations in cases:
            intervals = [(max(0,x-r),min(1,x+r),y) for x,y in observations]
            demands = []
            for i,j in EDGES:
                a,b,y = intervals[i]
                c,d,z = intervals[j]
                distance = max(a,c)-min(b,d)
                demands.append(max(F(0),abs(y-z)-k*max(distance,0)))
            scores = [(sum(a*b for a,b in zip(p,demands))/8,p) for p in PACK]
            best = max(s for s,p in scores)
            matched = [s for s,p in scores if 1 not in p]
            step,order,diagonal = [sum(v for v,(i,j) in zip(demands,EDGES)
                                        if int(i/2)==int(j/2) and mask==0
                                        or i%2==j%2 and mask==1
                                        or i+j==3 and mask==2)/4 for mask in range(3)]
            require(sorted(matched)==sorted((step,order,diagonal)))
            rows.append((best,step,order,diagonal,best-max(matched)))
        joint,step,order,diagonal,gap = zip(*rows,strict=True)
        avg = lambda v: sum(v)/n
        out[r,k] = (avg(joint),sum(t>0 for t in joint),avg(step),avg(order),
                    avg(diagonal),sum(t>0 for t in gap),avg(gap))
    return out


def read(text):
    lines = text.splitlines()
    require(len(lines)==9 and lines[0].split()==
            'radius slope joint positive step order diagonal triangle_count triangle_excess'.split())
    data = {}
    for (r,k),line in zip(SETTINGS,lines[1:],strict=True):
        u,v,joint,n,step,order,diagonal,t,gap = line.split()
        require((F(u),int(v))==(r,k))
        row = F(joint),int(n),F(step),F(order),F(diagonal),int(t),F(gap)
        a,b,c,d,e,f,g = row
        require(0 <= f <= b <= 512 and 0 <= g <= a <= 1)
        require((f==0)==(g==0) and (b==0)==(a==0))
        require(min(c,d,e)>=0 and max(c,d,e)<=a-g)
        require((k and r) or f==0)
        data[r,k]=row
    return data


def report(text):
    data = read(text)
    n,excess = data[F(1,512),1][-2:]
    verdict = (f'The triangle bound was strictly stronger on {n} of 512 nights.'
               if n else 'The triangle bound never exceeded the best disjoint pairing on the 512 nights.')
    lines = ['# Smooth forecasts from uncertain arrival frost', '',
             '**'+verdict+'** The [primary calculation](RobustPlan.md) used a slope limit of one and a reading radius of 1/512. The mean excess after averaging over the four cases was '+f'{float(excess):.8g}.', '',
             'Each synthetic night supplies two weather orders at each of two integration steps. The target is the frost response to 180 seconds of idling with automatic defrost relative to parking. The decoder may use the arrival frost reading and knows which night it is. It must respond smoothly and cannot see either the order or the step unless we supply a flag.', '',
             '## Best possible mean error under the specified restrictions', '',
             'Each case incurs its largest absolute error over allowed readings. The joint column averages the best achievable error over the four cases and then over nights. Positive counts nights with nonzero joint loss. Step and Order give the optima with the indicated flag. Diagonal reveals whether the binary order and step indicators differ. Revealing both gives zero. These optima use the targets to design a separate decoder for each night.', '',
             '| Radius | Slope | Joint | Positive | Step | Order | Diagonal | Triangle wins | Mean excess |',
             '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for (r,k),(a,b,c,d,e,f,g) in data.items():
        lines.append(f'| {r} | {k} | {float(a):.8g} | {b} | {float(c):.8g} | {float(d):.8g} | {float(e):.8g} | {f} | {float(g):.8g} |')
    lines.extend(['', 'Each disjoint pairing is a lower bound on joint loss. The excess subtracts the best pairing **within each night**. Subtracting the largest of the three displayed column means can give a different answer.', '',
                  '## Verification and scope', '',
                  'The [solver](robust.py) constructs four feasible error allowances. The independent [check](robust_report.py) reads the two exports directly and enumerates six edge multiplicities with at most two incidences at each vertex. Every such sum divided by eight bounds the four-case mean from below. The independent maxima and counts must match the [exact fractions](robust.txt).', '',
                  'Both resolutions reuse the same training histories. The radius and slope are design assumptions. No inference about performance on unseen weather, the quality of a fitted material or actual sensor accuracy follows from these bounds.'])
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    raw = Path(__file__).with_name('robust.txt').read_text()
    require(read(raw)==replay(records()))
    print(report(raw),end='')
