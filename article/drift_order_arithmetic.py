"""Fixed arithmetic paths for the adjacent normal tables."""
from hashlib import sha256
from itertools import product
from math import isqrt
import numpy as np
from drift_order_unit import U, HERE, get_fields, model, enclose, unit, solve, replay, SCALE

PLAN = 'b631373ec51d5f8d8f6ed706d00e7a9d347bbd3221c058a87a46cca5385fe34c'
D = 1<<149
MODES = ('wide','repack','half','raw')


def normalize(y,mode):
    assert mode in MODES
    dtype = np.float16 if mode=='half' else np.float32
    a = np.asarray(y,dtype=np.float64)/SCALE
    if mode=='raw':
        return a
    v = a.astype(dtype)
    with np.errstate(under='ignore'):
        x2,y2,z2 = v*v
        t = (x2+y2)+z2
        assert np.all(t>0) and np.isfinite(t).all() and t.dtype==dtype
        result = v/np.sqrt(t)
        assert result.dtype==dtype and np.isfinite(result).all()
        if mode=='repack':
            result = result.astype(np.float16)
        return result.astype(np.float64)


def options(values,mode):
    starts = [0]
    data = []
    controls = []
    for row in values:
        bins = [enclose(x) for x in row]
        choices = list(product(*(sorted({a,b}) for a,m,b in bins)))
        controls.append(len(data)+choices.index(tuple(m for a,m,b in bins)))
        data.extend(choices)
        starts.append(len(data))
    out = [tuple(int(float(x)*D) for x in y) for y in normalize(np.array(data).T,mode).T]
    gap = max(sum((v-k*(D//U))**2 for v,k in zip(z,unit(y),strict=True))
              for z,y in zip(out,data,strict=True))
    return [out[a:b] for a,b in zip(starts,starts[1:])],[out[k] for k in controls],gap,len(data)


def study(table,rows,g,mode):
    total = [0]*3
    counts = [0]*4
    largest = n = 0
    for j in range(16):
        opts,near,gap,size = options([tuple(map(float,t[j,:3])) for t in table],mode)
        largest = max(largest,gap)
        n += size
        scores = []
        for op in (min,max):
            value,y,width = solve(opts,g,op)
            assert width<=4 and replay(rows,y)==value
            scores.append(value)
        lo,hi = scores
        counts[0 if lo>0 else 1 if hi<0 else 2 if lo<0<hi else 3] += 1
        scores.append(replay(rows,near))
        assert lo<=scores[2]<=hi
        total = [x+y for x,y in zip(total,scores,strict=True)]
    bound = isqrt(largest)+1+2*(D//U)
    return total,counts,n,bound


def main():
    assert __debug__ and sha256((HERE/'DriftOrderArithmeticPlan.md').read_bytes()).hexdigest()==PLAN
    fields,_,arms = get_fields(True)
    table,rows,g = model(fields,arms)
    print('denominator',D*D*164*16,'error_scale',D)
    print('mode min max nearest positive negative mixed endpoint triples error_upper budget')
    for mode in MODES:
        totals,counts,n,bound = study(table,rows,g,mode)
        print(mode,*totals,*counts,n,bound,int(bound*2**17<=D))


if __name__=='__main__':
    main()
