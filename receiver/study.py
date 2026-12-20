"""Apply the receiver brackets to the fixed nominal snow witness only."""
from fractions import Fraction as F
from pathlib import Path
import sys

from cone import A, B, RADII
from verify import geometry

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent/'cross-view'
sys.path.insert(0,str(ORIGINAL))
import bound as nominal

CUTS = tuple(F(t,100) for t in (1,2,5))


def readings(text):
    assert nominal.envelope(A,B)==(nominal.S,nominal.S)
    result = {}
    for line in text.splitlines()[1:]:
        sample,band,*rest = line.split()
        if band!='700':
            continue
        count,left,right,*angles = rest
        assert sample not in result and count=='294'
        assert tuple(map(int,angles))==A+B
        r = F(left)
        assert F(right)==r and 0<r<1
        result[sample] = (1+r)/(1-r)
    assert list(result)==['S1','S2','S3']
    return result


def loss(x,y,m):
    if min(x,y,m)<=0:
        raise ValueError('readings and ratio must be positive')
    return max(F(0),(x-m*y)/(x+m*y))


def classify(x,y,l,u,t):
    if x<y or y<=0 or l<1 or u<l or not 0<=t<1:
        raise ValueError('invalid directed comparison')
    target = x*(1-t)/(y*(1+t))
    if u<target:
        return 'excluded'
    if target<=1 or l>target:
        return 'compatible'
    return 'unresolved'


def check_decision(x,y,l,u,t,decision):
    # Compare optimal pairwise tolerances directly. Equality to a nonconstant
    # limiting witness does not show that the limiting ratio is attained.
    a,b = loss(x,y,u),loss(x,y,l)
    assert 0<=a<=b<=loss(x,y,F(1))
    if a>t:
        assert decision=='excluded'
    # At zero tolerance the clipped loss b cannot distinguish an exact
    # boundary from a strict crossing. Preserve that sign for this check.
    elif b<t or (t==0 and x<l*y) or loss(x,y,F(1))<=t:
        assert decision=='compatible'
    else:
        assert decision=='unresolved'


def display(x,up):
    a,b = x.numerator*10**8,x.denominator
    n = -((-a)//b) if up else a//b
    return f'{n//1000000}.{n%1000000:06d}'


def index(data):
    return 'diffuse' if data is None else ':'.join(map(str,data))


def score(brackets,source):
    observed = readings(source)
    lines = ['radius_deg L U lower_ray_k_i_j upper_cell_k_i_j']
    for g in RADII:
        l,u,w,c = brackets[g]
        lines.append(f'{g} {l} {u} {index(w)} {index(c)}')
    lines.append('radius_deg sample min_error_pct_lower min_error_pct_upper at_1pct at_2pct at_5pct')
    for g in RADII:
        l,u,_,_ = brackets[g]
        for sample,r in observed.items():
            a,b = loss(r,F(1),u),loss(r,F(1),l)
            outcomes = []
            for t in CUTS:
                flag = classify(r,F(1),l,u,t)
                check_decision(r,F(1),l,u,t,flag)
                outcomes.append(flag)
            lines.append(' '.join((str(g),sample,display(a,False),display(b,True),*outcomes)))
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    verified = geometry()
    print(score(verified,(ORIGINAL/'bounds.txt').read_text(encoding='ascii')),end='')
