"""Check a decoder or prove infeasibility directly in angular coordinates."""
from fractions import Fraction as Q
from itertools import accumulate


def check(rows, t, feasible, witness):
    k = len(rows[0])-1
    intervals = [[(y*(1-t),y*(1+t)) for y in row] for row in rows]
    active = [r for r in intervals if max(lo for lo,_ in r)>min(hi for _,hi in r)]
    assert all(isinstance(x,(int,Q)) and x>=0 for x in witness)
    if feasible:
        assert len(witness)==k+2*len(active)
        curve = [0]+list(accumulate(witness[:k]))
        assert curve[-1]==1
        args = iter(witness[k:])
        decoded = []
        for r in intervals:
            base = max(lo for lo,_ in r)
            gain = Q(0)
            if base>min(hi for _,hi in r):
                a,b = next(args),next(args)
                assert a>0
                base,gain = Q(b,a),Q(1,a)
            else:
                low,high = min(rows[len(decoded)]),max(rows[len(decoded)])
                base = Q(2*low*high,low+high)
            assert all(lo<=base+gain*q<=hi for q,(lo,hi) in zip(curve,r))
            decoded.append((base,gain))
        return curve,decoded
    # The endpoint cap must have zero multiplier. Each scale and offset
    # coefficient must be nonnegative. Each increment must have weight >=1.
    assert len(witness)==2*(k+1)*len(active)+1 and witness[-1]==0
    args = iter(witness)
    weights = [0]*(k+1)
    for r in active:
        offset = scale = 0
        for j,(lo,hi) in enumerate(r):
            upper,lower = next(args),next(args)
            weights[j] += upper-lower
            offset += upper-lower
            scale += lo*lower-hi*upper
        assert min(offset,scale)>=0
    assert all(sum(weights[i:])>=1 for i in range(1,k+1))
