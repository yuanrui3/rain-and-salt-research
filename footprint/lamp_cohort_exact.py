"""Test interpolation of the two existing lower certificates."""
from fractions import Fraction as F
from lamp_cohort_shift import HERE,sha256
from lamp_cohort_fixture import source

PLAN='72407ccef9bdc08f48f88e84558ff7f1d669cf950778d120cdad9e24a0bfa23d'
TOL=F(1,10**12)

def crossing(a,b,x,y):
    assert a<b and x>0>y
    return (b*x-a*y)/(x-y)

def bound():
    rows=[tuple(map(int,line.split())) for line in
          (HERE/'lamp-cohort-radius.txt').read_text().splitlines()[1:]]
    assert len(rows)==8
    scores={}
    for t,h,num,den,seed,i,j,count in rows:
        assert den>0 and (t,h) not in scores
        if h<2:
            assert num>0 and count==0
        else:
            assert (seed,i,j)==(83,7,5)
        scores[t,h]=F(num,den)
    a,b=sorted({t for t,h in scores})
    assert all(scores[t,2]==scores[t,3] for t in (a,b))
    lo,hi=F(a,10**10),F(b,10**10)
    assert 0<lo<hi<=F(1,12)
    root=crossing(lo,hi,scores[a,2],scores[b,2])
    z,coeff=source(83)
    terms=[]
    for row,(_,weight) in zip(z,coeff,strict=True):
        if weight:
            d=list(map(F,row))
            terms.append((sum(d)/12,d[4]-d[6],int(weight)))
    def value(t):
        return sum(c*abs(x+t*y) for x,y,c in terms)/(56*110)-TOL
    assert value(lo)==scores[a,3] and value(hi)==scores[b,3]
    internal=endpoint=flat=0
    for x,y,_ in terms:
        u,v=x+lo*y,x+hi*y
        internal+=u*v<0
        endpoint+=bool((u==0)^(v==0))
        flat+=u==v==0
    return root,value(root),len(terms),internal,endpoint,flat

def main():
    assert __debug__ and sha256((HERE/'LampCohortExactPlan.md').read_bytes()).hexdigest()==PLAN
    t,m,n,i,e,f=bound()
    print('radius_decimal terms interior endpoint flat attained')
    print(f'{float(t):.14f}',n,i,e,f,int(m==0))
    print('radius_fraction',t)
    print('actual_margin',m)

if __name__=='__main__':
    main()
