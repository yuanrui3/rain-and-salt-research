"""Compare the streaming rule to offset enumeration and archived sets."""
from itertools import product
from pathlib import Path
from test_contact_read import rebuild
from contact_bias_decision import decide

HERE = Path(__file__).resolve().parent


def oracle(z,group,r):
    states = {None}
    for segment in ([range(13)] if group=='channel' else [range(6),range(6,13)]):
        merged = set()
        for offset in range(-2*(10-r),2*(10-r)+1):
            frontier = states.copy()
            for t in segment:
                center = z[t]-offset
                if t<2:
                    if abs(center)>2*r:
                        frontier = set()
                        break
                    continue
                new = set()
                if center-2*r<=10 and center+2*r>=-10:
                    new.update(frontier)
                if frontier and (center-2*r< -10 or center+2*r>10):
                    new.add(t)
                frontier = new
            merged.update(frontier)
        states = merged
    choices = {'never' if t is None else 'censored' if t>=10 else str(t) for t in states}
    assert choices
    return next(iter(choices)) if len(choices)==1 else 'ambiguous'


_,data = rebuild()
prior = (HERE/'contact-bias-loss.txt').read_text().splitlines()[1:]
seen = 0
for line in prior:
    name,q,g,w,r,n,labels = line.split()
    if q=='given' and w=='all':
        z = [v[0]-v[1] for v in data[name]]
        assert decide(iter(z),g,int(r))==oracle(z,g,int(r))==(labels if n=='1' else 'ambiguous')
        seen += 1
assert seen==242
for z in ([0]*12,[0]*14,[1]+[0]*12,[0,1]+[0]*11,[0]*12+[True]):
    try:
        decide(z,'channel',0)
    except ValueError:
        continue
    raise AssertionError('bad stream accepted')
table = (HERE/'contact-bias-decision.txt').read_text().splitlines()[1:]
assert len(table)==22
for row,(group,r) in zip(table,product(('channel','reset'),range(11)),strict=True):
    forced = censored = 0
    for final in product((-14,-11,-10,0,10,11,14),repeat=3):
        z = [0]*10+list(final)
        label = oracle(z,group,r)
        assert decide(iter(z),group,r)==label
        censored += label=='censored'
        forced += any(oracle([0]*12+[v],group,r)=='censored' for v in set(final))
    assert row.split()==[group,str(r),'343',str(censored),str(forced),str(censored-forced)]
assert decide([0]*10+[14,-14,0],'channel',1)=='censored'
