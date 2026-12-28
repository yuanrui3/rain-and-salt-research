"""Dyadic certificate on the total variation ball around uniform lighting."""
from lamp_cohort_shift import HERE,sha256,TRANSFERS
from lamp_cohort_fixture import source

PLAN='7363379abd0d08055be7e1e1473ef0f686dc5399963f324d0943469ebef631f0'
K=10**10

def prepare(seed):
    z,c=source(seed)
    pairs=[[float(q).as_integer_ratio() for q in r] for r in z]
    return pairs,c.tolist()

def pack(rows,unit):
    cases=[]
    for pairs,coeff in rows:
        terms=[]
        for inputs,cs in zip(pairs,coeff,strict=True):
            x=[n*(unit//d) for n,d in inputs]
            y=sum(x)
            terms.append((x,K*y,(y>0)-(y<0),*cs))
        cases.append(terms)
    return cases

def audit(cases,unit,t):
    assert 0<=12*t<=K
    den=12*K*unit*56*110
    minima=[None]*4
    fails=[0]*4
    for seed,terms in enumerate(cases):
        for i,j in [(-1,-1),*TRANSFERS]:
            m=n=p=q=0
            for x,y,sg,a,b in terms:
                v=y+12*t*(x[j]-x[i])
                w=abs(v)
                m+=a*(sg*v if a>0 else w)
                n+=a*w
                p+=b*(sg*v if b>0 else w)
                q+=b*w
            assert m<=n and p<=q
            for h,value in enumerate((m,n,p,q)):
                margin=value*10**12-den
                fails[h]+=int(margin<=0)
                row=margin,seed,i+1,j+1
                if minima[h] is None or row<minima[h]:
                    minima[h]=row
    for h,(margin,seed,i,j) in enumerate(minima):
        print(t,h,margin,den*10**12,seed,i,j,fails[h])
    return not (fails[0] or fails[2]),bool(fails[1] or fails[3])

def main():
    assert __debug__ and sha256((HERE/'LampCohortRadiusPlan.md').read_bytes()).hexdigest()==PLAN
    rows=[prepare(i) for i in range(201)]
    unit=max(d for pairs,_ in rows for r in pairs for n,d in r)
    cases=pack(rows,unit)
    print('tv_units condition margin_num denominator seed donor recipient nonpositive')
    low=18127586
    good,_=audit(cases,unit,low)
    audit(cases,unit,low+1)
    if not good:
        hi=low
        low=0
        assert audit(cases,unit,0)[0]
        while hi-low>1:
            mid=(hi+low)//2
            if audit(cases,unit,mid)[0]:
                low=mid
            else:
                hi=mid

if __name__=='__main__':
    main()
