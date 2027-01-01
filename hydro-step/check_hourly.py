"""Independent formula and scoring checks after the comparison has finished."""
from fractions import Fraction as F
from math import exp, fsum, isfinite
from itertools import product
from compare import main


def envelope(x,g,path):
    r,s=exp(-1/48),exp(-1/840)
    b=h=0.
    for i,p in enumerate(path):
        b+=min(p,10)/r**i
        h=max(h,x+b-59.4/r**i)
        yield r**i*(x+b-h),h


def reference(x,g,path):
    r,s=exp(-1/48),exp(-1/840)
    pairs=list(envelope(x,g,path))
    for n in range(1,9):
        soil=r*pairs[n-1][0]
        ground=s**n*g+(1-r)*fsum(s**(n-i)*pairs[i][0] for i in range(n))
        bypass=fsum(max(0,t-10) for t in path[:n])
        overflow=(1-r)*fsum(r**i*pairs[i][1] for i in range(n-1))+r**(n-1)*pairs[n-1][1]
        runoff=bypass+overflow
        release=x+g+fsum(path[:n])-soil-ground-runoff
        yield soil,ground,runoff,release


def audit(pred,truth,stats,report):
    groups=('light','capacity','bypass','second')
    paths=((0,.5,0,1.5,0,0,0,0),(8,4,2,0,0,0,0,0),
           (15,0,0,0,0,0,2,0),(4,7,0,0,0,1,4,3))
    cases=list(product((4,25,44,50.4,57),(32,81),groups))
    assert len(truth)==80 and len(pred)==5
    exact_ties=0
    other_near=0
    for key in cases:
        x,g,name=key
        for side in (0,1):
            path=paths[groups.index(name)][::1-2*side]
            rows,label,gap,_,_=truth[(*key,side)]
            formula=tuple(reference(x,g,path))
            assert len(rows)==len(formula)==8
            assert all(abs(float(v)-w)<=1e-9 for a,b in zip(rows,formula) for v,w in zip(a,b))
            if x+sum(min(p,10) for p in path)<=59.4 and sum(max(0,p-10) for p in path)==5:
                assert rows[-1][2]==5 and gap==0
                exact_ties+=1
            elif float(gap)<=1e-9:
                other_near+=1
            if float(gap)>1e-9:
                assert label==(formula[-1][0]>=50 and formula[-1][2]<=5)
    assert exact_ties>0
    print('rate-certified tie paths',exact_ties,'other near paths',other_near)
    for name,rolls in pred.items():
        regret,brier=F(0),F(0)
        errors=[[] for _ in range(4)]
        wrong=dict.fromkeys(groups,0)
        for key in cases:
            actual,modeled=[],[]
            for rev in (False,True):
                address=(*key,rev)
                forecast=rolls[address]
                ref=truth[address][0]
                for j,record in enumerate(forecast):
                    for k,z in enumerate(record.state.accounts()):
                        assert isfinite(z)
                        errors[k].append(abs(z-float(ref[j][k])))
                x=forecast[-1].state
                actual.append(int(ref[-1][0]>=50 and ref[-1][2]<=5))
                modeled.append(int(x.x>=50 and x.runoff<=5))
                alt=rolls[(key[0],113-key[1],key[2],rev)][-1].state
                assert (x.x,x.runoff)==(alt.x,alt.runoff)
            for f in (1,2,3):
                a=f*actual[0]+(4-f)*actual[1]
                m=f*modeled[0]+(4-f)*modeled[1]
                wrong[key[2]]+=int((a>2)!=(m>2))
                oracle=max(0,2*a-4)
                predicted=(2*a-4) if m>2 else 0
                regret+=F(oracle-predicted,4)
                brier+=F((a-m)**2,16)
        assert report[name]==(sum(wrong.values()),regret/120,brier/120,tuple(wrong.values()))
        for col,mae in zip(errors,stats[name][0]):
            assert len(col)==640 and abs(sum(col)/640-mae)<1e-9
    print('PASS overflow envelope, second score calculation and groundwater exclusion')


if __name__=='__main__':
    assert __debug__
    audit(*main())
