"""Find the first local linkage radius allowing a normal ranking reversal."""
from registration_rank import HERE,sha256,EPS,c,np,matrices,gap,Fraction
from registration import assign

PLAN='338f2a9315e0688c61808719495082485471f9527e23bf9ce7f0dce9c83fb3fc'

def limited(groups,costs,radius,check=None):
    total=Fraction(0)
    ids=np.arange(221)
    for g,(matrix,u) in zip(groups,costs,strict=True):
        xy=c.f.XY[g]
        d2=((xy[:,None]-xy[None,:])**2).sum(axis=2)
        blocked=2*len(g)*max(abs(matrix.flat[i]) for i in range(matrix.size))+1
        a=np.where(d2<=radius,matrix,blocked)
        p,x,y=assign(a.tolist())
        assert all(d2[i,j]<=radius for i,j in enumerate(p))
        ids[g]=np.array(g)[p]
        total-=Fraction(sum(x)+sum(y),221*u)
        if check:
            check(g,matrix,p,x,y,radius)
    return total,ids

def main():
    assert __debug__ and sha256((HERE/'RegistrationRadiusPlan.md').read_bytes()).hexdigest()==PLAN
    table=c.trial.fit(*c.trial.training())
    print('s squared_radius gap moved sum_squared max_squared table neural order')
    for t in (3,7,8):
        states,target=c.matched(t)
        groups,values=matrices(states,target,table)
        costs=gap(values['table'],values['neural'],1)
        radii=sorted({int(((c.f.XY[i]-c.f.XY[j])**2).sum()) for g in groups for i in g for j in g})
        for radius in radii:
            value,ids=limited(groups,costs,radius)
            d=((c.f.XY[ids]-c.f.XY)**2).sum(axis=1)
            def score(name):
                return sum(Fraction(sum(a[i,j,1] for i,j in enumerate([g.index(ids[k]) for k in g])),221*u)
                           for g,(a,u) in zip(groups,values[name],strict=True))
            first,second=score('table'),score('neural')
            assert first-second==value
            print(t,radius,f'{float(value):.14e}',np.count_nonzero(d),d.sum(),d.max(),
                  f'{float(first):.14e}',f'{float(second):.14e}',','.join(map(str,ids)))
            if value>EPS:
                break
        else:
            raise AssertionError('missing reversal')

if __name__=='__main__':
    main()
