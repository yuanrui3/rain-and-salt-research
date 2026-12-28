"""Smallest post hoc observation sets certifying a definite final decision."""
from hashlib import sha256
from itertools import combinations,product
from pathlib import Path
from contact_read import records
from contact_bias_decision import decide,GRID

ROOT = Path(__file__).resolve().parent
PLAN = '7716cf93da9b0f552cd7a83cee02d585bf2316c6e5e246f4c70711e6be5d34da'


def minimal(z,group,r):
    label = decide(z,group,r)
    if label=='ambiguous':
        return label,()
    if label!='censored':
        start = 2 if label=='never' else int(label)
        return label,(tuple(range(start,13)),)
    e = 2*r
    d = 2*(10-r)
    if group=='channel':
        d = min(d,e)
    windows = {t:(max(-d,z[t]-10-e),min(d,z[t]+10+e)) for t in (10,11,12)}
    for size in (1,2):
        conflicts = tuple(c for c in combinations(windows,size)
                          if max(windows[t][0] for t in c)>min(windows[t][1] for t in c))
        if conflicts:
            return label,conflicts
    raise AssertionError('censoring without an interval witness')


if __name__=='__main__':
    assert __debug__ and sha256((ROOT/'LossCertificatePlan.md').read_bytes()).hexdigest()==PLAN
    print('case group residual decision minimum count earliest')
    for name,(_,v) in records().items():
        for group,r in product(('channel','reset'),range(11)):
            label,sets = minimal([s[0] for s in v['signed']],group,r)
            print(name,group,r,label,len(sets[0]) if sets else '-',len(sets),
                  ','.join(map(str,sets[0])) if sets else '-')
    print('group residual triples one two')
    for group,r in product(('channel','reset'),range(11)):
        sizes = [len(s[0]) for y in product(GRID,repeat=3)
                 for label,s in [minimal([0]*10+list(y),group,r)] if label=='censored']
        print(group,r,len(GRID)**3,sizes.count(1),sizes.count(2))
