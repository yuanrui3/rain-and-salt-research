"""Lower bounds from rounded scores in the registered contrast coordinates."""
from decimal import Decimal
from fractions import Fraction
from itertools import product
from pathlib import Path


def records(root):
    ice=[r.split() for r in (root/'midpoint.txt').read_text().splitlines()]
    shade=[r.split() for r in (root/'vector-gap.txt').read_text().splitlines()]
    coarse={'ice':ice[0][-1],'rough':shade[1][4],'normal':shade[2][4]}
    keys=[('18023','0'),*product(map(str,range(18024,18040)),map(str,range(4)))]
    arms=['main','both']
    for j,arm in enumerate(arms):
        for channel in coarse:
            rows=[]
            for i,(s,k) in enumerate(keys):
                if channel=='ice':
                    r=ice[2+i]
                    assert r[:2]==[s,k]
                    m,e=r[7+j],r[11+j]
                else:
                    r=shade[3+4*i+2*j+int(channel=='normal')]
                    assert r[:4]==[s,k,arm,channel]
                    e,m=r[4:6]
                rows.append((m,e,coarse[channel]))
            yield arm,channel,rows


def bounds(row,T):
    m,e,c=map(T,row)
    u=T('1e-14')
    assert min(e,c)>u and e>=m and m-u>c+u
    ratio=(m-u)/(e+u)
    gap=m-u-(c+u)
    assert 0<ratio<1 and gap>0
    return ratio*1000,gap*1000000


def main():
    print('arm channel sample retained_percent minimum_shift_x1e6')
    for arm,name,rows in records(Path(__file__).parent):
        for label,items in [('original',rows[:1]),('grid',rows[1:])]:
            results=[]
            for T in (Fraction,Decimal):
                pairs=[bounds(row,T) for row in items]
                results.append([int(min(col)) for col in zip(*pairs)])
            a,b=results
            assert a==b
            r,g=a
            print(arm,name,label,f'{r//10}.{r%10}',g)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
