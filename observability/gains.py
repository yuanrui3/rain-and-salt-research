"""Exact illustrative scores. No image files or benchmark implementation."""
from fractions import Fraction as F


def gain(x, y):
    a = sum(i*i for i in x)
    if not a:
        return F(0)  # every scale gives zero output
    b = sum(i*j for i,j in zip(x,y,strict=True))
    g = F(b,a)
    assert g >= 0 and sum(i*(i*g-j) for i,j in zip(x,y,strict=True)) == 0
    return g


def evaluate(p, mode):
    target = (1,2,2,4)
    if mode == 'fixed':
        a = b = 1
    elif mode == 'shared':
        a = b = gain(p, target)
    else:
        assert mode == 'separate'
        a,b = gain(p[:2],target[:2]),gain(p[2:],target[2:])
    e = [v*g-y for v,g,y in zip(p,(a,a,b,b),target,strict=True)]
    return a,b,sum(x*x for x in e),sum((e[i+2]-e[i])**2 for i in (0,1))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for name, p, expected in [
        ('unchanged',(1,2,1,2),[(5,5),(F(5,2),5),(0,0)]),
        ('doubled',(2,4,4,8),[(25,5),(0,0),(0,0)]),
        ('zero',(0,0,0,0),[(25,5)]*3)]:
        for mode, want in zip(('fixed','shared','separate'),expected,strict=True):
            result = evaluate(p,mode)
            assert result[2:] == want
            print(name,mode,*result)
    assert evaluate((2,3,3,5),'fixed')[2:] == (4,0)
