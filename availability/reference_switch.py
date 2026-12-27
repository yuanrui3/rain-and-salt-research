"""Sharp limits on changing the numerical reference for whole nights."""
from fractions import Fraction as Q

EPS = Q(1,10**10)


def preference(v):
    return int(v>EPS)-int(v< -EPS)


def limits(original,alternate):
    if not len(original) or len(original)!=len(alternate):
        raise ValueError('Incomplete pairing')
    a,b = [list(map(Q,values)) for values in (original,alternate)]
    n = len(a)
    mean = sum(a)/n
    other = sum(b)/n
    direction = preference(mean)
    delta = [y-x for x,y in zip(a,b,strict=True)]
    mid = (mean+other)/2
    rad = sum(map(abs,delta))/(2*n)
    low,high = mid-rad,mid+rad
    assert low==sum(min(x,y) for x,y in zip(a,b,strict=True))/n
    assert high==sum(max(x,y) for x,y in zip(a,b,strict=True))/n
    if not direction:
        return low,high,0,'undefined'
    ranked = sorted(range(n),key=lambda i:direction*delta[i])

    def first(strict):
        def hit(m):
            return direction*m < -EPS if strict else direction*m <= EPS
        def replay(k):
            mask = set(ranked[:k])
            return sum(b[i] if i in mask else a[i] for i in range(n))/n
        total = sum(a)
        for k,i in enumerate(ranked,1):
            if delta[i]*direction>=0:
                break
            total += delta[i]
            if hit(total/n):
                assert hit(replay(k)) and not hit(replay(k-1))
                return k
        assert not hit(low if direction>0 else high)
        return 'impossible'
    return low,high,first(False),first(True)
