"""Enumerate offset signatures as pair bitsets and search forward by subset size."""
from itertools import combinations
from functools import reduce
from operator import and_,or_
import numpy as np
from patch_bias import patterns,solve,compatible,sites,ALL
from patch_read import P,N,I,J,MODES,CHANNELS,data,load_model
from patch_noise import separation


def pack(x):
    return int.from_bytes(np.packbits(x,bitorder='little').tobytes(),'little')


UNIVERSE = (1<<len(I))-1


def signatures(t,h):
    result = []
    for k in range(4):
        row = []
        for s in range(P):
            f = t[:,s,k]
            cols = [f] if not h else [f,np.r_[f[0],f[:-1]],np.r_[f[1:],f[-1]]]
            vals = [sum(np.clip(x+d,0,255)*(256**i) for i,x in enumerate(cols)) for d in (-1,0,1)]
            row.append([pack(a[I]==b[J]) for a in vals for b in vals])
        result.append(row)
    return result


def pairs(sig,chosen,local):
    out = UNIVERSE
    for channel in sig:
        if local:
            for s in chosen:
                out &= reduce(or_,channel[s])
        elif chosen:
            out &= reduce(or_,(reduce(and_,group) for group in zip(*(channel[s] for s in chosen))))
    return out


def verify(inputs,h,sl):
    tables = [m[:,sl] for t,m,r in inputs]
    sig = [r[sl] for t,m,r in inputs]
    for t,m,r in inputs:
        d = separation(t,sl,h)
        clean = pack(d.max(axis=1)==0)
        shared = pairs(r[sl],range(P),False)
        local = pairs(r[sl],range(P),True)
        indep = pack(d.max(axis=1)<=2)
        assert not (clean&~shared or shared&~local or local&~indep)
    for local in (True,False):
        stats,choices = solve(tables,local)
        if local:
            fixed = choices[0][0]
        reject = []
        for m,r,(count,gap,example) in zip(tables,sig,stats):
            for selected in (tuple(range(P)),fixed):
                mask = sum(1<<i for i in selected)
                assert pairs(r,selected,local)==pack(compatible(m,local,mask))
            allpairs = pairs(r,range(P),local)
            assert allpairs.bit_count()==count
            reject.append(pack(J-I>gap))
            assert not allpairs&reject[-1]
            if count:
                a,b = map(int,example.split(','))
                assert b-a==gap and allpairs&pack((I==a)&(J==b))
            else:
                assert gap==0 and example=='-'
        for size in range(P+1):
            best = [v for v in combinations(range(P),size)
                    if all(not (pairs(r,v,local)&bad) for r,bad in zip(sig,reject))]
            if best:
                assert best==[a for a,b in choices]
                break
        else:
            raise AssertionError


if __name__=='__main__':
    # At the boundary the difference sequence (0,1,1) is not constant.
    a,b = np.array([0,0,1]),np.array([0,1,2])
    assert np.array_equal(a,(b-1).clip(0,255)) and len(set(b-a))>1
    constant = np.zeros((N,P,4),int)
    for local in (True,False):
        assert solve([patterns(constant,0)[:,:1]],local)[1]==[((),0)]
    model = load_model()
    for h in (0,1):
        inputs = []
        for mode in MODES:
            t = data(mode,model)
            inputs.append((t,patterns(t,h),signatures(t,h)))
        for sl in CHANNELS.values():
            verify(inputs,h,sl)
