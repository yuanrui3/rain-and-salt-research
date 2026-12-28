"""Support bounds for a common surface assignment across two shader comparisons."""
from coupled_audit_common import MODES,HERE,sha256,np,stored,F
from coupled_audit_surface import optimize

PLAN='145a00b4fab67b407ace7df40ee1f4b2a012fa154e25504d2911cb29d7ff3491'

def exact():
    data=stored(512)
    return [[[F(float(x)) for x in row] for row in data[k][:,1]] for k in MODES]

def mean(rows,labels):
    return sum(row[j] for row,j in zip(rows,labels,strict=True))/len(rows)

def bound(a,b,w):
    cost=[[u-w*v for u,v in zip(x,y,strict=True)] for x,y in zip(a,b,strict=True)]
    unit=max(x.denominator for row in cost for x in row)
    labels,price=optimize([[int(v*unit) for v in row] for row in cost])
    free=sum(map(min,cost))/len(cost)
    constrained=mean(cost,labels)
    print('weight',w,'free',free,'balanced',constrained)
    print('means',*(f'{float(x):.12f}' for x in (free,constrained,mean(a,labels),mean(b,labels))))
    print('labels',''.join(map(str,labels)))
    print('prices',*(F(p,unit) for p in price))
    return constrained>(1+w)*F(1,10**12)

def main():
    assert __debug__ and sha256((HERE/'CoupledAuditNestingPlan.md').read_bytes()).hexdigest()==PLAN
    a,b=exact()
    if not bound(a,b,F(1)):
        for w in (F(1,2),F(3,4),F(5,4),F(3,2)):
            bound(a,b,w)
    rng=np.random.default_rng(27411)
    for i in range(32768):
        labels=rng.permutation(np.arange(128)%4).tolist()
        x,y=mean(a,labels),mean(b,labels)
        if x>0>=y:
            print('converse',i,f'{float(x):.12f}',f'{float(y):.12f}',''.join(map(str,labels)))
            break
    else:
        print('converse absent')

if __name__=='__main__':
    main()
