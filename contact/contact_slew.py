"""Smallest contrast offset slew allowing a quiet last three seconds."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product,combinations
from pathlib import Path
from contact_read import records
from contact_bias_decision import GRID

ROOT = Path(__file__).resolve().parent
PLAN = '22898974def1dc9062bcc620ac27bbb355a39d28b002c281059174f6190b298f'
SPEEDS = (0,F(1,2),1,2,4,40)


def release(final,group,r):
    if group not in ('channel','reset') or len(final)!=3 or type(r)!=int or not 0<=r<=10:
        raise ValueError('unsupported comparison')
    bound,e = 2*(10-r),2*r
    d = min(bound,e)
    intervals = [(1,-d,d)] if group=='channel' else []
    for t,y in enumerate(final,10):
        a,b = max(-bound,y-10-e),min(bound,y+10+e)
        if a>b:
            return None
        intervals.append((t,a,b))
    return max(F(max(0,a-v,u-b),j-i)
               for (i,a,b),(j,u,v) in combinations(intervals,2))


def main():
    assert __debug__ and sha256((ROOT/'ContactSlewPlan.md').read_bytes()).hexdigest()==PLAN
    print('group r s0 s0.5 s1 s2 s4 s40 first_positive')
    for group,r in product(('channel','reset'),range(11)):
        times = [release(y,group,r) for y in product(GRID,repeat=3)]
        print(group,r,*(sum(t is None or t>s for t in times) for s in SPEEDS),
              min((t for t in times if t),default='-'))
    print('case group release_by_r_0_to_10')
    for name,(_,v) in records().items():
        y = [s[0] for s in v['signed']][-3:]
        for group in ('channel','reset'):
            times = [release(y,group,r) for r in range(11)]
            print(name,group,*('inf' if t is None else t for t in times))


if __name__=='__main__':
    main()
