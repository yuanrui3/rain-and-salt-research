"""Independent lattice reachability, no graph distances."""
from functools import lru_cache
from collections import Counter
from contact_rate import options,ROOT,records,PLAN,sha256
from contact_slew_decision import boundary,label

assert __debug__ and sha256((ROOT/'ContactRatePlan.md').read_bytes()).hexdigest()==PLAN


def interval(a,b):
    assert -160<=a<=b<=160
    return ((1<<(b-a+1))-1)<<(a+160)


all_x = interval(-160,160)
quiet = interval(-10,10)


@lru_cache(maxsize=32768)
def grow(bits,k):
    if not bits:
        return 0
    if k is None:
        return all_x
    size = 1
    while size<=2*k:
        shift = min(size,2*k+1-size)
        bits |= bits<<shift
        size += shift
    return (bits>>k)&all_x


def travel(layer,unlinked,s,k):
    if unlinked:
        union = 0
        for bits in layer:
            union |= bits
        return [grow(union,k)]*len(layer)
    if not s:
        return [grow(bits,k) for bits in layer]
    assert s==1
    return [grow(a|b|c,k) for a,b,c in zip([0]+layer,layer,layer[1:]+[0])]


def lattice(y,reset,r,s,k):
    cap = 20-2*r
    offsets = range(-cap,cap+1)
    layer = [all_x]*len(offsets)
    history = []
    for t,a in enumerate(y):
        if t:
            layer = travel(layer,reset and t==6,s,None if t<=4 else k)
        allowed = interval(0,0) if t<2 else all_x
        layer = [bits & allowed & interval(a-b-2*r,a-b+2*r)
                 for bits,b in zip(layer,offsets,strict=True)]
        if not any(layer):
            return set()
        history.append(layer)
    outcomes = set()
    future = [all_x]*len(offsets)
    for t in range(12,1,-1):
        valid = [past & later for past,later in zip(history[t],future,strict=True)]
        if any(z & ~quiet for z in valid):
            outcomes.add(str(t) if t<=9 else 'C')
        future = travel([z & quiet for z in valid],reset and t==6,s,None if t<=4 else k)
    if any(future):
        outcomes.add('N')
    return outcomes


for y,reset,k,truth in [
    ([0]*12+[10],0,10,{'N'}),
    ([0]*12+[11],0,11,{'C'}),
    ([0]*12+[11],0,10,set()),
    ([0]*6+[12]*7,1,0,{'N'}),
    ([0]*6+[12]*7,0,0,set()),
    ([0]*6+[21]*7,1,0,set()),
    ([0]*4+[40]+[0]*8,0,0,set()),
    ([0]*4+[40]*9,0,0,{'C'})]:
    assert options(y,reset,0,0,k)==lattice(y,reset,0,0,k)==truth
lines = iter((ROOT/'contact-rate.txt').read_text().splitlines())
assert next(lines).endswith('K0 K5 K10 K20 K40 K60 K80 K120 free')
curves = records()
counts = Counter()
grid = [0,5,10,20,40,60,80,120,None]
for reset in (0,1):
    for s in (0,1):
        for name,(_,v) in curves.items():
            y = [row[0] for row in v['signed']]
            for r in range(11):
                a,b,c,d,*cells = next(lines).split()
                assert [a,b,c,d]==[str(reset),str(s),name,str(r)]
                sets = [lattice(y,reset,r,s,k) for k in grid]
                assert all(options(y,reset,r,s,k)==z for k,z in zip(grid,sets,strict=True))
                assert cells==[''.join(sorted(z)) or '-' for z in sets]
                assert all(z<=w for z,w in zip(sets,sets[1:]))
                old = label(boundary(y,'reset' if reset else 'channel',r),s)
                forced = next(iter(sets[-1])) if len(sets[-1])==1 else 'ambiguous'
                assert old=={'C':'censored','N':'never'}.get(forced,forced)
                for k,z in zip(grid,sets):
                    j = (int(old=='ambiguous') if not z else
                         2 if old!='ambiguous' else 3 if len(z)==1 else 4)
                    counts[reset,s,k,j]+=1
assert next(lines).startswith('reset s K ')
for reset in (0,1):
    for s in (0,1):
        for k in grid:
            assert next(lines).split()==[str(reset),str(s),'free' if k is None else str(k),
                                        *(str(counts[reset,s,k,j]) for j in range(5))]
assert not list(lines)
