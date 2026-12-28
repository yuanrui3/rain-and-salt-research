"""Independent geometry and allowed-edge certificates for coordinate checks."""
from linkage_parity import HERE,PLAN,sha256,masks,optimize
from test_linkage_code import (np,table,bins,costs,depth,scalar,pred,move_terms,
                               replay,TIMES,d,c)

assert __debug__ and sha256((HERE/'LinkageParityPlan.md').read_bytes()).hexdigest()==PLAN

def tags(i,method,on):
    x,y=divmod(i,13)
    xy=tuple(scalar(v,8) for v in pred['neural',2][on,i,:2])
    return {'none':(), 'xy8':xy, 'sum':((x+y)%2,), 'pair':(x%2,y%2),
            'sum_xy8':((x+y)%2,*xy)}[method]

def proof(terms,allowed,radius):
    def dual(g,matrix,p,x,y,r):
        actual=terms[bins.index(g)][0]
        assert sorted(p)==list(range(len(g)))
        for i,a in enumerate(g):
            assert allowed[a,g[p[i]]]
            assert actual[i,p[i]]==x[i]+y[p[i]]
            for j,b in enumerate(g):
                if allowed[a,b]:
                    assert x[i]+y[j]<=actual[i,j]
    value,ids=optimize(bins,terms,allowed,radius,dual)
    assert sorted(ids)==list(range(221)) and allowed[np.arange(221),ids].all()
    return value,ids

def main():
    entries=[(i,j,d(i,j)) for i in range(221) for j in range(221)
             if d(i,j)<=4 and np.array_equal(depth[:,i],depth[:,j])]
    rows=(HERE/'linkage-parity.txt').read_text().splitlines()[1:]
    assert len(rows)==15
    for (r,name,allowed),line in zip(masks(bins,table),rows,strict=True):
        a,b,n,m,*values=line.split()
        assert (int(a),b)==(r,name)
        expected=np.zeros_like(allowed)
        for i,j,dist in entries:
            expected[i,j]=dist<=r and tags(i,name,0)==tags(j,name,1)
        assert np.array_equal(expected,allowed)
        assert int(n)==int(expected.sum())-221
        value,ids=proof(move_terms(bins),expected,r)
        assert sum(int(i!=j) for i,j in enumerate(ids))==int(m)==value*221
        for t,text in zip(TIMES,values,strict=True):
            best,ids=proof(costs[t],expected,r)
            assert f'{float(best):.14e}'==text
            c.close(float(best),replay(t,ids))
        if (name=='sum' and r==1) or (name=='pair' and r<=2):
            assert int(n)==0
    for radius,method in [(2,'sum'),(4,'pair')]:
        i,j=next((i,j) for i,j,z in entries if z==radius and tags(i,method,0)==tags(j,method,1))
        assert tags(j,method,0)==tags(i,method,1)
    i,j=next((i,j) for i,j,z in entries if z==1)
    assert tags(i,'sum',0)!=tags(j,'sum',1)
    # Replacing the original source index j with the destination i hides the error.
    assert tags(i,'sum',0)==tags(i,'sum',1)

if __name__=='__main__':
    main()
