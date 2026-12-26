"""Exact two-record proportionality checks on open weight intervals."""
from itertools import combinations, combinations_with_replacement


def patterns(p=(0,)):
    if len(p)==8:
        yield p
    else:
        for k in range(max(p)+2):
            yield from patterns(p+(k,))


def coefficients(p):
    # For every upper triangular entry, evaluate the two Gram matrices
    # scaled by two for action loss and by one for interaction loss.
    n = max(p)+1
    def row(a,b,c,d):
        return [(int(b==k)-int(a==k),int(d==k)-int(c==k)) for k in range(n)]
    first,second = row(*p[:4]),row(*p[4:])
    def gram(r,i,j):
        x,y = r[i]
        u,v = r[j]
        return x*u+y*v,(x-y)*(u-v)
    return [(*gram(first,i,j),*gram(second,i,j))
            for i,j in combinations_with_replacement(range(n),2)]


def certify(entries):
    # Weights (1+t,1), t>0. Either every minor is identically zero
    # or exhibit one strictly signed polynomial throughout this interval.
    zero = True
    for (a,i,b,j),(c,k,d,l) in combinations(entries,2):
        r = (a+b)*(k+l)-(i+j)*(c+d)
        s = a*(k+l)+(a+b)*k-i*(c+d)-(i+j)*c
        t = a*k-i*c
        if r or s or t:
            zero = False
            if min(r,s,t)>=0 or max(r,s,t)<=0:
                return False
    if not zero:
        raise ValueError('No uniform sign certificate')
    # Vanishing interaction cannot determine a nonzero action form.
    return any(i or j for a,i,b,j in entries) or not any(a or b for a,i,b,j in entries)


def classify(p):
    entries = coefficients(p)
    equal = certify([(0,0,a+b,i+j) for a,i,b,j in entries])
    left = certify(entries)
    right = certify([(b,j,a,i) for a,i,b,j in entries])
    return left,equal,right


if __name__=='__main__':
    from collections import Counter
    print(Counter(classify(p) for p in patterns()))


def robust(records):
    """Return whether every positive weighting admits universal recovery."""
    edges = set()
    kinds = set()
    seen = False
    for a,b,c,d in records:
        seen = True
        x = frozenset((a,b))
        y = frozenset((c,d))
        if a!=b:
            edges.add(x)
        if c!=d:
            edges.add(y)
        if a==b and c==d:
            continue
        if a==b or c==d:
            kinds.add('single')
        elif x!=y:
            return False
        elif a==c:
            kinds.add('duplicate')
        else:
            kinds.add('opposite')
    if not seen:
        raise ValueError('Empty population')
    if not edges:
        return True
    if len(edges)==1:
        return kinds!={'duplicate'}
    return len(kinds)==1 and 'duplicate' not in kinds
