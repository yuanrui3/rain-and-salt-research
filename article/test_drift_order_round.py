"""Exhaust each component independently after signed schedule cancellation."""
from bisect import bisect_left
from itertools import product
from struct import pack, unpack
import numpy as np
from drift_order_round import HERE, get_fields, model, enclose, optimize, direct

scale = 1<<24
halves = [unpack('>e',pack('>H',i))[0] for i in range(0x7c00)]
levels = [-v for v in halves[:0:-1]]+halves


def neighbors(x):
    i = bisect_left(levels,x)
    low = levels[i-int(levels[i]!=x)]
    return tuple(int(v*scale) for v in (low,unpack('>e',pack('>e',x))[0],levels[i]))


for x in [-0.1,0.,-0.,1.,-2**-25,2**-25,1+2**-11]:
    assert neighbors(x)==enclose(x)
# Repeating a key across two schedules cancels an otherwise nonzero contrast.
toy = [(1,(0,1,1,0)),(-1,(0,1,1,0))]
for val in product((-1,0),repeat=2):
    assert direct(toy,val)==0
for sense in (-1,1):
    assert optimize({},[(-1,0,0)]*2,sense)[0]==0

fields,_,arms = get_fields(True)
table,rows,g = model(fields,arms)
keys = sorted({key for arm in arms for row in arm for key in row})
assert len(keys)==len(table)==190
basis = np.eye(len(keys),dtype=np.int64)
gram = np.zeros_like(basis)
for polarity,arm,values in zip((-1,1),arms,fields,strict=True):
    for row,v in zip(arm,values,strict=True):
        i,j,k,l = [keys.index(t) for t in row]
        for t,cell in zip(row,v,strict=True):
            assert np.array_equal(table[keys.index(t)],cell)
        delta = (basis[k]-basis[i])-(basis[l]-basis[j])
        gram += polarity*np.outer(delta,delta)
assert {(int(i),int(j)):int(gram[i,j])*(1+(i!=j))
        for i,j in zip(*np.nonzero(np.triu(gram)),strict=True)}==g
pending = set(np.nonzero(gram)[0].tolist())
groups = []
while pending:
    todo = [pending.pop()]
    block = []
    while todo:
        i = todo.pop()
        block.append(i)
        linked = pending.intersection(np.flatnonzero(gram[i]))
        todo.extend(linked)
        pending -= linked
    groups.append(block)
assert len(groups)==18 and max(map(len,groups))==13


def brute(limits):
    # Worst possible sum of absolute products fits signed int64.
    assert max(abs(int(x)) for row in limits for x in row)**2 * int(abs(gram).sum())<2**63
    a = np.asarray(limits,dtype=np.int64)
    low,high = 0,0
    for block in groups:
        options = [sorted(set([limits[i][0],limits[i][-1]])) for i in block]
        y = np.array(list(product(*options)),dtype=np.int64)
        h = gram[np.ix_(block,block)]
        v = ((y@h)*y).sum(axis=1)
        low += int(v.min())
        high += int(v.max())
    return [low,*map(int,((a.T@gram)*a.T).sum(axis=1)),high]


report = (HERE/'drift-order-round.txt').read_text().splitlines()
assert report[0]==f'keys 190 denominator {164*16*scale**2}'
for line,channels in zip(report[2:],[(3,),(0,1,2)],strict=True):
    sites = []
    free = edges = 0
    for j in range(16):
        values = []
        for c in channels:
            limits = [neighbors(float(t[j,c])) for t in table]
            assert limits==[enclose(float(t[j,c])) for t in table]
            mask = {i for i,(a,_,b) in enumerate(limits) if a!=b}
            free += len(mask)
            edges += sum(i!=j and i in mask and j in mask for i,j in g)
            values.append(brute(limits))
        sites.append([sum(v) for v in zip(*values,strict=True)])
    expected = [sum(v) for v in zip(*sites,strict=True)]
    counts = [sum(a>0 for a,*_,b in sites),sum(b<0 for a,*_,b in sites),
              sum(a<0<b for a,*_,b in sites),sum(a==0 or b==0 for a,*_,b in sites)]
    assert list(map(int,line.split()[1:]))==expected+counts+[free,3,edges]
