"""Common-reference displacement bounds for the fixed neural predictions."""
from decimal import Decimal
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path


def radii(a,b,drift):
    """a and b are loss intervals. drift bounds the worse path's RMS schedule drift."""
    if not (0<=a[0]<=a[1] and 0<=b[0]<=b[1] and drift>=0):
        raise ValueError('invalid intervals')
    gap = b[0]-a[1]
    if gap<=drift:
        return None
    return gap/2, gap/4, (a[1]+b[1]+drift)/2


def interval(token):
    v = Decimal(token)
    if not v.is_finite() or v<0:
        raise ValueError('invalid loss')
    x = F(v)
    r = F(10)**v.as_tuple().exponent/2 + F(1,10**11) + x/10**9
    return max(F(0),x-r),x+r


def display(x,up):
    units = x*10**9
    n = -(-units//1) if up else units//1
    return f'{n//1000}.{n%1000:03d}'


def report(raw):
    rows = [s.split() for s in raw.splitlines()]
    yield 'channel better worse safe_contrast safe_endpoint tie_upper (millionths)'
    for channel in ('rough','normal'):
        scores = {}
        for path in ('FC','CC','CF'):
            key = ['errors','10','3600',channel,path]
            (early,late,d), = [r[7:] for r in rows if r[:5]==key]
            if not early or early!=late or Decimal(d)!=0:
                raise ValueError('missing, duplicated or changing schedule rows')
            scores[path] = interval(early),interval(d)[1]
        for i,j in combinations(sorted(scores,key=lambda x:scores[x][0]),2):
            values = radii(scores[i][0],*scores[j])
            if values is None:
                yield f'{channel} {i} {j} inconclusive'
            else:
                yield ' '.join([channel,i,j,*[display(x,k==2) for k,x in enumerate(values)]])


if __name__=='__main__':
    print(*report(Path(__file__).with_name('results.txt').read_text()),sep='\n')
