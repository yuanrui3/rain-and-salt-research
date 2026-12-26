from fractions import Fraction as Q
import numpy as np
from sweep import sweep,encode,peaks
from intervals import histogram

for i in range(45247):
    assert encode(Q(i,45247),45247)==i
    assert encode(Q(2*i+1,90494),45247)==i
assert encode(1,45247)==45246


def canonical(j,f):
    return (min(j,240),f) if j>10 and f else (0,0)


initial = [(0,0)]*721
initial[17],initial[719],initial[720],initial[43],initial[89] = (11,1),(241,5),(240,6),(12,1),(12,0)
events = [(1,17,0,10),(3,17,1,0),(6,719,0,240),(7,720,0,239),
          (9,43,1,0),(10,720,1,5),(14,89,0,11)]
groups = [(t,t,[(k,c,v)]) for t,k,c,v in events]
slots = [t//4 for t,*_ in events]
rows = list(sweep(initial,groups,slots,2,canonical))
bounds = [Q(t,16) for t in (0,1,3,6,7,8,9,10,14,16)]
assert [r[2] for r in rows]==[{17},{17},set(),{719},{719,720},{43,720},{720},set(),{89}]
assert [set(r[3]) for r in rows]==[{17},set(),set(),set(),{720},{43,720},{720},set(),set()]
for channel,weights in ((2,[7,7,2]),(3,[12,3,1])):
    assert histogram([len(r[channel]) for r in rows],bounds)==dict(enumerate(Q(w,16) for w in weights))
assert encode(bounds[5],2)==1  # The preceding interval excludes this edge.
fields = {}
for _,_,_,pairs in rows:
    for pair in pairs.values():
        for p in pair:
            n = np.tile([-.6,0.,.8],(16,1))
            r = np.zeros(16)
            if p==(239,6):
                n[15,0] = .6
            if canonical(*p)==(12,1):
                r[2] = 1/255
            fields[p] = n,r
assert peaks([r[3] for r in rows],fields)==[(1.2,4,720,15),(1/255,5,43,2)]
swap = {719:720,720:719}
alternative = [(t,t,[(swap.get(k,k),c,v)]) for t,k,c,v in events]
initial[719],initial[720] = initial[720],initial[719]
other = list(sweep(initial,alternative,slots,2,canonical))
assert [len(r[2]) for r in rows]==[len(r[2]) for r in other] and other[3][2]!={719}
print('Bin ownership, time sets, saturation, magnitude witnesses and label swap passed')
