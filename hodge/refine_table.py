"""Validate the fixed-budget selector comparison before summarizing ranks."""
from itertools import product
from math import isfinite
from pathlib import Path

HERE = Path(__file__).resolve().parent
METHODS = ('Original','Site','Area')
MATERIALS = ('analytic','table','neural')
ORIGINS = tuple(product(range(4),repeat=2))
GROUPS = ('plane','outside')


def rank(a,b):
    return 'tie' if abs(a-b)<=1e-12 else 'win' if a<b else 'loss'


def parse(lines):
    values,ranks = {},{}
    for line in lines:
        kind,mat,x,y,mode,*data = line.split()
        key = mat,(int(x),int(y)),mode
        if kind=='score':
            assert key not in values and len(data)==8
            n = int(data[0])
            cols = tuple(map(float,data[1:]))
            assert all(isfinite(v) and v>=0 for v in cols)
            assert 0<=n<=442 and (mode!='Original' or n==0)
            values[key] = n,*cols
        else:
            assert kind=='compare' and key not in ranks and len(data)==4
            ranks[key] = tuple(data)
    assert set(values)==set(product(MATERIALS,ORIGINS,METHODS))
    assert set(ranks)==set(product(MATERIALS,ORIGINS,METHODS[:2]))
    for (mat,o,mode),row in ranks.items():
        area = values[mat,o,'Area']
        other = values[mat,o,mode]
        assert row==tuple(rank(x,y) for x,y in zip(area[4:],other[4:],strict=True))
        if mode=='Original':
            assert area[3]**2<=other[3]**2+1e-14
            for which in METHODS[1:]:
                n,*cols = values[mat,o,which]
                if not n:
                    assert tuple(cols)==other[1:]
    return values,ranks


def summary(ranks):
    for mat,method,j in product(MATERIALS,METHODS[:2],range(2)):
        pairs = [(ranks[mat,o,method][j],ranks[mat,o,method][j+2]) for o in ORIGINS]
        counts = [sum(p[i]==state for p in pairs) for i in (0,1) for state in ('win','tie','loss')]
        yield mat,method,GROUPS[j],*counts,pairs.count(('loss','win'))


def verdict(ranks):
    return all(ranks['analytic',(0,0),m][2:]==('win','win') for m in METHODS[:2])


if __name__=='__main__':
    values,ranks = parse((HERE/'refine.txt').read_text().splitlines())
    print(verdict(ranks))
    for m in METHODS:
        print(m,*values['analytic',(0,0),m])
    for line in summary(ranks):
        print(*line)
