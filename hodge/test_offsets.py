"""Independently pair all lags and calculate RMS from the joint tick counts."""
from collections import Counter
from contextlib import redirect_stdout
from decimal import Decimal as D, localcontext
from io import StringIO
from offsets import fields, same_lags, report


def pair(a,b,width):
    # Keep the ordered pair of blocks but reflect and exchange the local indices.
    seen = set()
    for i in range(len(a)):
        for j in range(i+1,len(a)):
            r = i//width*width + width-1-j%width
            s = j//width*width + width-1-i%width
            assert 0 <= r < s < len(b) and s-r == j-i
            assert (r,s) not in seen
            assert a[j]-a[i] == b[s]-b[r]
            seen.add((r,s))
    return len(seen)


def symmetries(a,b):
    for source in (a,a[::-1]):
        for i in range(len(source)):
            shifted = source[i:]+source[:i]
            for sign in (1,-1):
                assert len({x-sign*y for x,y in zip(shifted,b)}) > 1


def contrast(a,b):
    transitions = Counter((a[i]-a[i-1],b[i]-b[i-1]) for i in range(1,32))
    assert Counter(a) == Counter(b)
    assert Counter(x for x,y in transitions.elements()) == Counter(y for x,y in transitions.elements())
    assert all(16-3*abs(s) > 0 for row in transitions for s in row)
    out = StringIO()
    with redirect_stdout(out):
        report()
    lines = out.getvalue().strip().splitlines()
    assert len(lines) == 6
    count = sum(c for (x,y),c in transitions.items() if x!=y)
    assert lines[1] == f'32 31 31 496 31 {count}'
    def light(s,direction):
        return (16-3*direction*s)/(5*D(16+s*s).sqrt())
    with localcontext() as ctx:
        ctx.prec = 48
        for row,title,d in zip(lines[3:],('normal','right','left'),(0,1,-1)):
            err = D(0)
            for (p,q),freq in transitions.items():
                if d:
                    sq = (light(p,d)-light(q,d))**2
                else:
                    sq = 2-2*(16+p*q)/D((16+p*p)*(16+q*q)).sqrt()
                err += freq*sq
            rms = (err/31).sqrt()
            assert row == f'{title} 1 {rms:.9f} {rms/2:.9f} {rms/2:.9f}'


def check():
    a,b = fields()
    assert a == tuple(map(int,'11201111334233332231222211201111'))
    assert b == tuple(map(int,'11112011333342332222312211112011'))
    assert a[:2] == b[:2] and a[-2:] == b[-2:]
    assert a[2] != b[2]
    assert pair(a,b,8)==496 and len(same_lags(a,b))==31
    symmetries(a,b)
    contrast(a,b)
    changed = list(b)
    changed[2],changed[4] = changed[4],changed[2]
    assert Counter(changed) == Counter(b) and len(same_lags(a,changed)) < 31
    try:
        pair(a,changed,8)
    except AssertionError:
        pass
    else:
        raise AssertionError('failed to detect the altered profile')
    print('PASS 496 mapped intervals, 128 transformations, altered profile and 48-digit arithmetic')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check()
