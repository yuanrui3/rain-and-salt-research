"""Audit both boundaries using individual observed codes and legal-edge duals."""
from linkage_tolerance import HERE,PLAN,sha256,np,RADII,TIMES,EPS,c,differences
from test_linkage_parity import proof
from test_linkage_code import scalar,depth,table,bins,costs,pred,d,replay

assert __debug__ and sha256((HERE/'LinkageTolerancePlan.md').read_bytes()).hexdigest()==PLAN
def diff(i,j):
    return max(abs(scalar(pred['neural',2][0,i,k],8)-scalar(pred['neural',2][1,j,k],8)) for k in (0,1))
links=[(i,j,d(i,j),diff(i,j)) for i in range(221) for j in range(221)
       if np.array_equal(depth[:,i],depth[:,j])]
def allowed_cost(r):
    out=np.full((221,221),256)
    for i,j,z,v in links:
        if z<=r:
            out[i,j]=v
    return out

def main():
    rows=iter((HERE/'linkage-tolerance.txt').read_text().splitlines()[1:])
    assert max(z for i,j,z,v in links)<=400
    for r in RADII:
        delta=allowed_cost(r)
        np.testing.assert_array_equal(delta,differences(table,bins,r))
        for t in TIMES:
            a,b,zero,full,first,below,peak,n0,n1,wins,order=next(rows).split()
            assert (int(a),int(b))==(r,t)
            q=int(first)
            assert 0<q<=255
            assert (delta<q).sum()-221==int(n0) and (delta<=q).sum()-221==int(n1)
            for k,z in [(0,zero),(255,full),(q-1,below),(q,peak)]:
                value,ids=proof(costs[t],delta<=k,r)
                assert f'{float(value):.14e}'==z and (value>EPS)==(k>=q)
                c.close(float(value),replay(t,ids))
            ids=list(map(int,order.split(',')))
            assert sorted(ids)==list(range(221)) and max(delta[np.arange(221),ids])==q
            c.close(replay(t,ids),float(peak))
            assert sum(replay(s,ids)>1e-12 for s in TIMES)==int(wins)
            for s in (2,12,14,16):
                actual=replay(s,ids)
                assert np.isfinite(actual)
                if s>=14:
                    assert actual==0
                if s==12:
                    c.close(actual,replay(s,np.arange(221)))
    assert not list(rows)

if __name__=='__main__':
    main()
