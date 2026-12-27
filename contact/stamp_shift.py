"""Rational bounds for translations of a unit lattice across a synthetic stamp."""
from fractions import Fraction as F
from math import isqrt


def quadrant(a,b,n):
    """Count x = a/n+i and y = b/n+j for nonnegative i and j."""
    assert 0<=a<=n and 0<=b<=n and n>0
    total = 0
    for j in range(5):
        rem = 144*n*n-9*(b+j*n)**2
        if rem>=0:
            total += 1+(isqrt(rem//4)-a)//n
    return total


def counts(u,v,n):
    """UR, UL, LR, LL. Domain 0 < u/n <= 1, 0 <= v/n < 1."""
    return tuple(quadrant(a,b,n) for a,b in ((u,v),(n-u,v),(u,n-v),(n-u,n-v)))


def values(q):
    a,b,c,d = q
    return F(8*a,8*a+4*b+6*c+2*d),a+b+c


def enclosure(i,j,n):
    pairs = [(i,j),(n-i-1,j),(i,n-j-1),(n-i-1,n-j-1)]
    lower = [quadrant(x+1,y+1,n) for x,y in pairs]
    upper = [quadrant(x,y,n) for x,y in pairs]
    return (values((lower[0],*upper[1:]))[0], values((upper[0],*lower[1:]))[0],
            sum(lower[:3]),sum(upper[:3]))


def search(limit):
    best = [None]*4
    witness = [None]*4
    open_cells = [(0,0)]
    n = 1
    for exponent in range(limit+1):
        remaining = []
        for i,j in open_cells:
            for u,v,s in ((i+1,j,n),(2*i+1,2*j+1,2*n)):
                a,b = values(counts(u,v,s))
                for k,x in enumerate((a,a,b,b)):
                    if best[k] is None or (x>best[k] if k%2 else x<best[k]):
                        best[k],witness[k] = x,(u,v,s)
            bounds = enclosure(i,j,n)
            if any((x>best[k] if k%2 else x<best[k]) for k,x in enumerate(bounds)):
                remaining.append((i,j))
        yield n,tuple(best),tuple(witness),remaining
        if not remaining:
            return
        open_cells = [(2*i+a,2*j+b) for i,j in remaining for a in (0,1) for b in (0,1)]
        n *= 2


def coupled(i,j,n):
    """Enclose a dyadic cell by enumerating its uncertain lattice memberships."""
    from itertools import product
    base = [0]*4
    free = []
    for x in range(-8,9):
        for y in range(-6,7):
            k = int(x<0)+2*int(y<0)
            # Cells are (i,i+1] times [j,j+1) in numerator units.
            f = [4*(x*n+i+a)**2+9*(y*n+j+b)**2-144*n*n
                 for a,b in ((0,0),(0,1),(1,0),(1,1))]
            if max(f)<=0:
                base[k]+=1
            elif min(f)<0 or f[2]==0:
                free.append((k,f))
    assert len(free)<=12
    outcomes = set()
    for mask in product((0,1),repeat=len(free)):
        absent = [f for bit,(_,f) in zip(mask,free) if not bit]
        present = [f for bit,(_,f) in zip(mask,free) if bit]
        # A difference is affine and a sum convex. A nonpositive corner
        # maximum cannot be strictly positive in the interior.
        if any(all(a<=b for a,b in zip(f,g)) for f in absent for g in present):
            continue
        if any(all(a+b<=0 for a,b in zip(f,g)) for f in absent for g in absent):
            continue
        q = base.copy()
        for bit,(k,_) in zip(mask,free):
            q[k]+=bit
        outcomes.add(values(q))
    assert outcomes
    return outcomes


def certify():
    n,best,witness,rest = list(search(8))[-1]
    for k,(u,v,s) in enumerate(witness):
        assert values(counts(u,v,s))[k//2]==best[k]
    for i,j in rest:
        for ratio,total in coupled(i,j,n):
            assert best[0]<=ratio<=best[1] and best[2]<=total<=best[3]
    return best,witness,rest


if __name__=='__main__':
    bounds,witnesses,cells = certify()
    for p in witnesses:
        q = counts(*p)
        print(p,q,*values(q))
    print('bounds',*bounds,'cells needing coupled checks',cells)
