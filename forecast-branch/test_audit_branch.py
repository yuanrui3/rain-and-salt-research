"""Invented paths with hidden, coincident and visible byte changes."""
from fractions import Fraction as Q
from audit_branch import pack,audit,precise
from enclose import isolate,heat_intervals,partition
from effective_trace import symbol


constants = Q(5,8),Q(1,3),Q(0)
# At exactly one hour the coverage value is 127.5. Two positive heats
# share the same float to machine precision but straddle that cut.
times = [0,3601]
from decimal import Decimal as D,localcontext
with localcontext() as ctx:
    ctx.prec = 65
    center = Q(D(15)/8*((D(1)/10800).exp()-1))
heats = [center-Q(1,10**28),center+Q(1,10**28)]
assert float(heats[0])==float(heats[1])
p,n = pack(constants,times,heats)
assert n==2 and p[:,1,0].tolist()==[128,127]
try:
    precise(constants,Q(0),3600,0)
except ArithmeticError:
    pass
else:
    raise AssertionError('Ambiguous decimal accepted')

constants = Q(7,8),Q(1,4),Q(1,3)
times = [0,319,3127,3127,6919]
limit,roots = isolate(*constants)
# The duplicate observation has identical time and channel by construction.
# Partition distinct times first, then duplicate the corresponding witnesses.
groups = partition(limit,roots,sorted(set(times)))
for _,_,events in groups:
    events[:] = [(idx,c,j) for k,c,j in events
                 for idx in ((2,3) if k==2 else (k+(k>2),))]
intervals = list(heat_intervals(*constants[:2],times,roots,groups))
raw,_ = pack(constants,times,[Q(0)])
row = raw[0].tolist()
changes = []
for _,_,events in groups:
    before = [symbol(*pair) for pair in row]
    for k,c,j in events:
        row[k][c] = j
    changes.append([i for i,pair in enumerate(row) if symbol(*pair)!=before[i]])
assert {0,1,2}<=set(map(len,changes))
for batch in (2,17,128):
    audit(constants,times,groups,intervals,changes,batch)
for ix in [0,126,len(groups)-1]:
    bad = changes.copy()
    bad[ix] = [0]
    try:
        audit(constants,times,groups,intervals,bad)
    except AssertionError:
        continue
    raise AssertionError('Accepted a change at time zero')
print('PASS near ties, repeated observations, batches and three corruptions')
