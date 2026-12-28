"""Decode each history and schedule cell independently on six synthetic rows."""
from math import fsum,sqrt
import numpy as np
from drift_order_gate import HERE,signatures,S,read
from fractions import Fraction as F
from test_drift_order_folds import rounded


def encode(v,fixed):
    if fixed:
        xy = [rounded(F(round(F(t)*8*32767),8*32767),'f') for t in v[:2]]
    else:
        xy = [rounded(t,'e') for t in v[:2]]
    r = rounded(1-rounded(sum(rounded(t*t,'f') for t in xy),'f'),'f')
    return tuple(map(float,[*xy,rounded(r,'f',True)]))

def gap(y):
    wet = y[2]-y[0]
    dry = y[3]-y[1]
    return sqrt(fsum(float(a-b)**2 for a,b in zip(wet.flat,dry.flat,strict=True))/16)


def replay(x,op):
    return np.array([[op(tuple(map(float,v))) for v in cell] for cell in x])


keys = signatures()
assert len(keys)==3 and sum(keys.values())==30
lines = (HERE/'drift-order-gate.txt').read_text().splitlines()
assert len(lines)==11
assert [keys[k] for k in sorted(keys)]==[11,15,4]
for j,key in enumerate(sorted(keys)):
    pair,g,h,*codes = key
    assert codes[0]==codes[2] and abs(codes[1]-codes[3])==1 and 0<h<1
    assert g==0 if pair==5 else 0<g<1
    assert lines[1+j].split()==list(map(str,[pair,keys[key],g.hex(),h.hex(),*codes,0,
                                             codes[3]-codes[1],1+(g>0),0]))
    for full in (0,1):
        cells = []
        for c,gate in zip(codes,[g,h,g,h],strict=True):
            weight = float(gate>0) if full else gate
            cell = S.material(np.array([c/255]),np.array([weight]),'neural')[0,:,:3]
            cells.append(cell)
        x = np.stack(cells)
        np.testing.assert_allclose(x,read(key,full),rtol=0,atol=1e-15)
        assert x.shape==(4,16,3) and np.max(abs(x[...,:2]))<=.125 and x[...,2].min()>0
        fixed = replay(x,lambda v:encode(v,True))
        half = replay(x,lambda v:encode(v,False))
        row = lines[5+2*j+full].split()
        assert list(map(int,row[:3]))==[pair,j,full]
        moves = [max(abs(x[t+2,s,c]-x[t,s,c]) for s in range(16) for c in range(2))
                 for t in (0,1)]
        assert moves[0]==0 and moves[1]>0
        values = [gap(t) for t in [x,fixed,half]]
        np.testing.assert_allclose(list(map(float,row[3:8])),moves+values,rtol=1e-11,atol=1e-15)
        equal = [int(np.array_equal(t[:2],t[2:])) for t in (fixed,half)]
        assert list(map(int,row[8:]))==equal+[int(values[0]>1e-12>=v) for v in values[1:]]
        assert equal==([0,0] if full else [1,int(pair==5)])

doc = (HERE/'DriftOrderGate.md').read_text()
for j,key in enumerate(sorted(keys)):
    change = f'{key[4]} → {key[6]}'
    moves = [f'{float(lines[5+2*j+t].split()[4]):.3e}' for t in (0,1)]
    assert f'| {key[0]} | {keys[key]} | {change} | {moves[0]} | {moves[1]} |' in doc
