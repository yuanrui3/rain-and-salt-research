"""Recover cancellation from equal-sign overlap or a dot product."""
from pathlib import Path
from math import hypot,fsum
from patch_drift import read,np,study


def local(a,b):
    x,y = hypot(*a),hypot(*b)
    d = hypot(*(a-b))
    if len(a)==1:
        k = 2*min(x,y) if a[0]*b[0]>0 else 0.
    else:
        k = 2*(x*y+sum(a*b))/(x+y+d) if x+y else 0.
    assert abs(x+y-k-d)<1e-12
    return (x+y)/2,d,k


def check():
    for u,v,want in [([0,0],[0,0],0),([1,0],[-1,0],0),([1],[2],2),([2,0],[3,0],4)]:
        assert local(np.array(u),np.array(v))[2]==want
    root = Path(__file__).parent
    p,t = read()
    archive = [r.split() for r in (study.ROOT/'penalties'/'weather.txt').read_text().splitlines()]
    rows = iter((root/'patch-cancellation.txt').read_text().splitlines())
    for key,col in [('ice_order',5),('rough_order',7),('normal_order',9)]:
        def compare(name,values):
            line = next(rows).split()
            assert line[:2]==[key,name]
            np.testing.assert_allclose(list(map(float,line[2:])),values,rtol=0,atol=1e-14)
        scores = []
        for arm in ('main','both'):
            z = p[arm][key]
            records = []
            for i in range(164):
                pairs = [local(z[i,j,h]-t[key][i,0,h],z[i,j+1,h]-t[key][i,1,h])
                         for j in (0,2) for h in range(z.shape[2])]
                records.append([fsum(v)/len(v) for v in zip(*pairs)])
            old, = [r for r in archive if r[:3]==['errors',arm,'average']]
            a = np.array(records)
            np.testing.assert_allclose(a.mean(axis=0)[:2],list(map(float,old[col:col+2])),atol=5.01e-12,rtol=0)
            scores.append(a)
        e,c,k = (scores[1]-scores[0]).T
        compare('change',[2*e.mean(),k.mean(),c.mean()])
        sign = lambda v: 0 if abs(v)<=1e-9 else (1 if v>0 else -1)
        cells = [(sign(u),sign(v)) for u,v in zip(e,c)]
        compare('counts',[cells.count((i,j)) for i in range(-1,2) for j in range(-1,2)])
        compare('parts',[fsum(v for cell,v in zip(cells,c) if (cell==(1,-1))==b)/164 for b in (True,False)])
        if key=='rough_order':
            out = [np.delete([e,c],i,axis=1).mean(axis=1) for i in range(164)]
            assert min(x[0] for x in out)>1e-9 and max(x[1] for x in out)< -1e-9
            compare('omit',[x for v in zip(*out) for x in (min(v),max(v))])
    assert not list(rows)


if __name__=='__main__':
    check()
