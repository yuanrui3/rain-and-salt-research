"""One pass over an eligible ample contrast stream, given observations only."""
from hashlib import sha256
from itertools import product
from pathlib import Path

PLAN = 'de56cbf4cfb175c5fbd9901c1536d98860326f698861117ec24860abbf0bd3ea'
ROOT = Path(__file__).resolve().parent
GRID = (-14,-11,-10,0,10,11,14)


def decide(readings,group,r):
    if type(r) is not int or not 0<=r<=10 or group not in ('channel','reset'):
        raise ValueError('unsupported model')
    e = 2*r
    b = 2*(10-r)
    d = min(b,e)
    latest_possible = latest_forced = None
    low,high = -d,d
    count = 0
    for t,y in enumerate(readings):
        count += 1
        if type(y) is not int or t>=13 or (t<2 and y!=0):
            raise ValueError('expected integer contrasts and zero baseline')
        if t<2:
            continue
        if t==6 and group=='reset':
            d = b
            low,high = -d,d
        if abs(y)+d+e>10:
            latest_possible = t
        if abs(y)-d-e>10:
            latest_forced = t
        if t>=10:
            low = max(low,y-10-e)
            high = min(high,y+10+e)
    if count!=13:
        raise ValueError('incomplete window')
    if low>high:
        return 'censored'
    if latest_possible is None:
        return 'never'
    if latest_possible==latest_forced:
        return str(latest_forced)
    return 'ambiguous'


if __name__=='__main__':
    assert __debug__ and sha256((ROOT/'ContactBiasDecisionPlan.md').read_bytes()).hexdigest()==PLAN
    print('group residual triples guaranteed_censor individual_forced missed')
    for group,r in product(('channel','reset'),range(11)):
        guaranteed = individual = 0
        radius = 2*r + (2*(10-r) if group=='reset' else 2*min(r,10-r))
        for final in product(GRID,repeat=3):
            result = decide(iter((0,)*10+final),group,r)
            guaranteed += result=='censored'
            individual += max(map(abs,final))>10+radius
        print(group,r,len(GRID)**3,guaranteed,individual,guaranteed-individual)
