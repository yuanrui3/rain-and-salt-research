"""Check every interval directly in seconds without the exponential cap formula."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as Q


def decimal(x):
    if isinstance(x,Q):
        return D(x.numerator)/D(x.denominator)
    return D(x)


def delay(a,b,m):
    a,b = decimal(a),decimal(b)
    def evaluate(x):
        return 3600*(1+b*x/(a*m)).ln()/b
    return evaluate


def audit(m,horizon,branches,edges,status,limit):
    assert len(edges)-1<=limit and edges[0]==0
    assert all(0<=x<y<=m for x,y in zip(edges,edges[1:]))
    if status=='fits':
        assert edges[-1]==m
    elif status=='over budget':
        assert edges[-1]<m and len(edges)==limit+1
    else:
        assert status=='blocked cell' and edges[-1]<m and len(edges)<=limit
    with localcontext() as ctx:
        ctx.prec = 70
        H = decimal(horizon)
        eps = D('1e-50')
        data = []
        for key,(a,b,events) in sorted(branches.items()):
            times = [(decimal(l),decimal(h)) for l,h in events]
            data.append((key,delay(a,b,m),times))
        first = blocked = None
        for i,x in enumerate(edges):
            if i==len(edges)-1 and status!='blocked cell':
                break
            y = edges[i+1] if i<len(edges)-1 else x
            witness = None
            for key,clock,times in data:
                start = clock(x)
                span = clock(y)-start
                longer = clock(y+1)-start if y<m else None
                # Check the two counters at the earliest possible time the
                # later member of each pair has appeared at the left endpoint.
                for j in range(1,len(times)):
                    zl,zh = times[j-1]
                    lo,hi = times[j]
                    if start+lo>H+eps:
                        break
                    if start+hi>H-eps:
                        raise ArithmeticError('Ambiguous horizon check')
                    if span>lo-zh-eps:
                        raise ArithmeticError('Unverified accepted interval')
                    if witness is None and longer is not None and longer>hi-zl+eps:
                        witness = (key,j-1,x,y+1,start+lo,start+hi)
            if y<m and witness is None:
                raise ArithmeticError('A longer interval may be feasible')
            if witness is not None:
                if first is None:
                    first = witness
                if x==y:
                    blocked = witness
        return first,blocked
