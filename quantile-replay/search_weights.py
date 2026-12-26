"""Recover nearest-grid counts using only a two-symbol replay callback."""
from fractions import Fraction as Q


def recover(left,right,bits,observe):
    """Return integer weights on the left symbols and interior query sizes.

    Endpoints are queried for every coordinate. Each interior call receives
    the indices sharing that heat, and must return their symbols in order.
    Passing None as the indices requests the entire observation vector.
    """
    if type(bits)!=int or bits not in (1,4,8):
        raise ValueError('Unexpected width')
    if not all(isinstance(x,Q) for x in (left,right)) or not 0<=left<right<=1:
        raise ValueError('Expected a positive rational heat interval')
    u,v = tuple(observe(left,None)),tuple(observe(right,None))
    if not u or len(u)!=len(v):
        raise ValueError('Mismatched or empty endpoints')
    active = tuple(i for i in range(len(u)) if u[i]!=v[i])
    scale = (1<<bits)-1
    found = {}
    loads = {}
    def visit(lo,hi,indices):
        if not indices:
            return
        if lo==hi:
            for i in indices:
                found[i] = lo
            return
        mid = (lo+hi)//2
        heat = left+(right-left)*Q(2*mid+1,2*scale)
        assert heat not in loads
        loads[heat] = len(indices)
        lower,upper = [],[]
        for i,s in zip(indices,observe(heat,indices),strict=True):
            if s==u[i]:
                upper.append(i)
            elif s==v[i]:
                lower.append(i)
            else:
                raise ArithmeticError('Unexpected third symbol')
        visit(lo,mid,tuple(lower))
        visit(mid+1,hi,tuple(upper))
    visit(0,scale,active)
    assert len(loads)<=scale and sum(loads.values())==len(active)*bits
    return found,loads
