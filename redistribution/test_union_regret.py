"""Direct simplex enumeration, with no planner or inversion imports."""
from fractions import Fraction as F
from pathlib import Path

LABEL=('Home','A','B')


def costs(radius):
    outside=[0]*3
    both=[0]*3
    for a in range(17):
        for b in range(17-a):
            c=16-a-b
            if abs(a-6)+abs(b-6)+abs(c-4)>32*radius:
                continue
            for gap in (False,True):
                vals=(0,-16 if gap else a+b-c,a-b+c)
                for i,d in enumerate(vals):
                    loss=F(max(vals)-d,16)
                    both[i]=max(both[i],loss)
                    if not gap:
                        outside[i]=max(outside[i],loss)
    return both,outside


def verify():
    rows=[]
    for k in range(17):
        r=F(k,16)
        exact,hull=costs(r)
        h=min(1,F(1,2)+2*r)
        a=min(2,F(5,4)+2*r)
        b=min(2,F(1,4)+4*r,F(3,4)+2*r)
        approximate=max(0,min(2,-F(1,4)+4*r,F(1,2)+2*r))
        assert exact==[h,a,b] and hull==[h,approximate,b],(k,exact,hull)
        chosen=exact.index(min(exact))
        filled=hull.index(min(hull))
        assert chosen==(2 if k<2 else 0) and filled==(1 if k<5 else 0)
        if k in (0,1,2,3,4,8,16):
            cols=(r,exact[2],LABEL[filled],hull[filled],exact[filled],LABEL[chosen],exact[chosen])
            rows.append('| '+' | '.join(map(str,cols))+' |')
    text=Path(__file__).with_name('PulseRegret.md').read_text()
    assert text.split('| --- | --- | --- | --- | --- | --- | --- |\n')[1].split('\n\n')[0].splitlines()==rows
    print('PASS 17 radii, 102 regrets, both ties and seven table rows')


if __name__=='__main__':
    assert __debug__
    verify()
