"""Independent clipped scalar enumeration and assignment verification."""
from itertools import product
from linkage_noise import HERE,PLAN,sha256,np,acceptance,records,adjust,RADII,TIMES
from test_linkage_tolerance import allowed_cost
from test_linkage_code import pred,scalar,replay

# Restore the original single trailing space on line five for the frozen plan hash.
assert __debug__ and sha256((HERE/'LinkageNoisePlan.md').read_bytes().replace(b'thresholds.\n',b'thresholds. \n')).hexdigest()==PLAN
x=np.array([[[scalar(v,8) for v in pair[:2]] for pair in branch] for branch in pred['neural',2]])
assert np.array_equal(x[0],x[1])
rows=iter((HERE/'linkage-noise.txt').read_text().splitlines()[1:])
results=records()
for b in range(3):
    codes=set(x.flat)|{0,1,254,255}
    possible={v:{min(255,max(0,int(v)+k)) for k in range(-b,b+1)} for v in codes}
    dist={(u,v):min(abs(i-j) for i,j in product(possible[u],possible[v])) for u,v in product(codes,repeat=2)}
    for (u,v),d in dist.items():
        assert d==max(0,abs(int(u)-int(v))-2*b)
    q,ok=acceptance(x,b)
    assert q==max(max(possible[v])-min(possible[v]) for v in x.flat)==2*b
    for j in range(2):
        assert all(dist[u,v]<=q for u,v in zip(x[0,:,j],x[1,:,j]))
    for r in RADII:
        delta=allowed_cost(r)
        assert np.array_equal(ok&(delta<256),delta<=4*b)
        for tag in ('3','7','8','joint'):
            row=next(rows).split()
            assert row[:5]==list(map(str,[b,r,q,4*b,tag]))
            threshold,ids=results[r,tag]
            if tag=='joint':
                assert threshold==max(results[r,str(t)][0] for t in TIMES)
            if threshold>4*b:
                assert row[5:]==['excluded','-','-','-']
                continue
            assert row[5]=='possible' and sorted(ids)==list(range(221))
            assert max(delta[np.arange(221),ids])<=4*b
            y=adjust(x,ids,b,q)
            assert all(v in possible[u] for u,v in zip(x.flat,y.flat))
            assert int(abs(y-x).sum())==int(np.maximum(abs(x[0]-x[1,ids])-q,0).sum())
            assert list(map(int,row[6:]))==[abs(y-x).max(),(x!=y).sum(),abs(y[0]-y[1,ids]).max()]
            assert int(row[-1])<=q
            assert all(replay(t,ids)>1e-12 for t in (TIMES if tag=='joint' else (int(tag),)))
assert not list(rows)
