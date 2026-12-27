"""Verify the scalar identity on a rational grid and audit the rounded record."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path


def classify(x):
    assert abs(abs(x)-D('1e-9'))>D('2e-14')
    return int(x>D('1e-9'))-int(x<-D('1e-9'))


def audit(root):
    def close(x,y):
        assert abs(x-y)<=D('2e-14'),(x,y)
    data=iter((root/'midpoint.txt').read_text().splitlines())
    a,b,c,d,m,h,error=next(data).split()
    assert [a,b,c,d]==['coarse','m','h','error']
    assert D(h)>0 and D(m)<=D(error)
    sweep=(root/'feature-draw.txt').read_text().splitlines()
    assert abs(D(error)-D(sweep[-3].split()[1]))<D('1e-12')
    assert next(data).split()[2:]==['midpoint','separation','change','delta_m','delta_h',
                                    'm0','m1','h0','h1','mae0','mae1']
    signs=[]
    for i,cell in enumerate([(18023,0),*product(range(18024,18040),range(4))]):
        s,k,*fields=next(data).split()
        assert (int(s),int(k))==cell
        p,r,t,dm,dh,m0,m1,h0,h1,e0,e1=map(D,fields)
        close(p+r,t)
        close(e1-e0,t)
        close(m1-m0,dm)
        close(h1-h0,dh)
        for mid,half,e in [(m0,h0,e0),(m1,h1,e1)]:
            assert min(half,mid)>=0 and max(mid,half)<=e<=mid+half
        if i==0:
            assert p>0>r and t>0
            continue
        assert all(abs(x-D(y))<D('1e-12')
                   for x,y in zip([t,e0,e1],sweep[i].split()[-3:],strict=True))
        signs.append(list(map(classify,[p,r,t,dm,dh,m0-D(error),m1-D(error),abs(r)-abs(p)])))
    assert next(data)=='metric lower tied higher'
    def counts(rows,j):
        return [sum(row[j]==v for row in rows) for v in (-1,0,1)]
    for j,name in enumerate(['midpoint','separation','change','delta_m','delta_h',
                             'm0_vs_coarse_error','m1_vs_coarse_error']):
        assert next(data).split()==[name,*map(str,counts(signs,j))]
    assert next(data).startswith('change cells midpoint_negative')
    for v in (-1,0,1):
        rows=[r for r in signs if r[2]==v]
        vals=[v,len(rows),counts(rows,0)[0],counts(rows,1)[0],
              sum(r[0]*r[1]==-1 for r in rows),*counts(rows,-1)]
        assert next(data).split()==list(map(str,vals))
    assert not list(data)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for x,y in product(range(-32,33),repeat=2):
        assert abs(x)+abs(y)==max(abs(x+y),abs(x-y))
    audit(Path(__file__).parent)
