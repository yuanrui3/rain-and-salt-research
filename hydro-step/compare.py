"""H3 synthetic comparison. Run this script with assertions enabled."""
from fractions import Fraction as F
from hashlib import sha256
from math import fsum
from pathlib import Path
from itertools import product
from hourly import State, METHODS, CAP, R, fit, predict

STORMS={
    'light':(0,.5,0,1.5,0,0,0,0),
    'capacity':(8,4,2,0,0,0,0,0),
    'bypass':(15,0,0,0,0,0,2,0),
    'second':(4,7,0,0,0,1,4,3)}
STARTS=tuple(product((4.,25.,44.,50.4,57.),(32.,81.)))
WEIGHTS=(F(1,4),F(1,2),F(3,4))
TOL=1e-9


def cases():
    for x,g in STARTS:
        for name,forward in STORMS.items():
            for reverse in (False,True):
                yield (x,g,name,reverse),forward[::-1] if reverse else forward


def changes_prefix(fn,path):
    alternative=path[:4]+(19.,19.,19.,19.)
    return fn(path)[:4]!=fn(alternative)[:4]


def collect():
    learned=fit()
    results={m:{} for m in METHODS}
    for key,path in cases():
        start=State(*key[:2])
        assert changes_prefix(lambda p:(sum(p),)*8,path)
        for name,rows in results.items():
            def roll(p):
                return predict(name,learned,start,p)
            steps=roll(path)
            assert len(steps)==8 and not changes_prefix(roll,path)
            assert steps==roll(path)
            assert steps[4:]==predict(name,learned,steps[3].state,path[4:])
            rows[key]=steps
    assert all(len(rows)==80 for rows in results.values())
    return results


def physical(rows,truth):
    errors=[[] for _ in range(4)]
    max_balance=max_overfill=0.
    invalid=clipped=0
    for key,path in cases():
        old=State(*key[:2])
        refs=truth[key][0]
        assert len(path)==len(rows[key])==len(refs)
        for i,(p,step,ref) in enumerate(zip(path,rows[key],refs)):
            y=step.state
            for err,value,target in zip(errors,y.accounts(),ref):
                err.append(abs(value-float(target)))
            water=fsum((*key[:2],*path[:i+1]))
            max_balance=max(max_balance,abs(fsum(y.accounts())-water))
            max_overfill=max(max_overfill,step.before-CAP)
            increments=(*y.accounts(),step.admitted,step.before-y.x,
                        y.runoff-old.runoff,y.release-old.release)
            invalid+=int(min(increments)<-TOL or step.admitted>min(p,10)+TOL or
                         step.before>CAP+TOL or y.x>R*CAP+TOL)
            clipped+=int(step.clipped>TOL)
            old=y
    assert all(len(e)==640 for e in errors)
    mae=tuple(fsum(e)/len(e) for e in errors)
    return mae,max_balance,invalid,max_overfill,clipped,max(map(max,errors))


def choose(prob,home_by=540):
    return home_by<600 and prob>F(1,2)


def readout(steps):
    end=steps[-1].state
    return end.x>=50 and end.runoff<=5


def choices(labels):
    assert not choose(F(1),600) and not choose(F(1,2))
    issues={}
    for (x,g),name in product(STARTS,STORMS):
        f,b=(int(labels[x,g,name,side]) for side in (False,True))
        for w in WEIGHTS:
            p=w*f+(1-w)*b
            issues[x,g,name,w]=(p,choose(p))
    assert len(issues)==120
    return issues


def score(decisions,target):
    assert decisions.keys()==target.keys()
    misses=dict.fromkeys(STORMS,0)
    regret=excess=F(0)
    for key,(p,trip) in decisions.items():
        q,ideal=target[key]
        misses[key[2]]+=int(trip!=ideal)
        regret+=max(F(0),2*q-1)-trip*(2*q-1)
        difference=q*((1-p)**2-(1-q)**2)+(1-q)*(p*p-q*q)
        assert difference==(p-q)**2
        excess+=difference
    return sum(misses.values()),regret/120,excess/120,tuple(misses.values())


def main():
    assert __debug__
    # The public directory was renamed. Check both the published plan
    # and the exact original bytes after undoing that one link change.
    plan=Path(__file__).with_name('Plan.md').read_bytes()
    assert sha256(plan).hexdigest()=='48fe1fb277364927e4cb86e9e708fdbe32b77922acbdc0fa8c82889076f0697d'
    assert plan.count(b'../hydrology/Results.md')==1
    original=plan.replace(b'../hydrology/Results.md',b'../hydro30/Results.md')
    assert sha256(original).hexdigest()==(
        '06befcde67a2158b09dc9feab264eba23bd313962eb06d69a1f271519509f16c')
    # Finish every member and selection before computing the reference.
    pred=collect()
    decisions={m:choices({k:readout(y) for k,y in rows.items()}) for m,rows in pred.items()}
    from oracle import ledger
    truth={k:ledger(*k[:2],p) for k,p in cases()}
    target=choices({k:v[1] for k,v in truth.items()})
    gap=min(v[2] for v in truth.values())
    counts=[sum(v[j] for v in truth.values()) for j in (3,4)]
    mixed=sum(int(truth[x,g,name,False][1]!=truth[x,g,name,True][1])
              for (x,g),name in product(STARTS,STORMS))
    trips=sum(t for _,t in target.values())
    ties=sum(p==F(1,2) for p,_ in target.values())
    print('rate and capacity rejections',*counts,'minimum boundary gap',float(gap))
    print('paired starts with different outcomes',mixed,'mixed issues',3*mixed,
          'reference ties',ties,'reference trips',trips)
    assert min(counts)>0 and mixed==ties and mixed>0 and 0<trips<120
    near={k[:3] for k,v in truth.items() if float(v[2])<=TOL}
    safe={k:v for k,v in target.items() if k[:3] not in near}
    print('issues with a near threshold',3*len(near),'other issues',len(safe))
    stats={}
    print('model soil groundwater runoff release balance invalid peak_overfill clipped peak_error')
    for name in METHODS:
        data=stats[name]=physical(pred[name],truth)
        print(name,*(f'{v:.10g}' for v in (*data[0],*data[1:])))
    print('model wrong regret excess_Brier light capacity bypass second')
    report={}
    for name in METHODS:
        missed,regret,brier,by_family=report[name]=score(decisions[name],target)
        print(name,missed,regret,brier,*by_family)
    assert stats['analytical'][-1]<=TOL and stats['analytical'][2]==0
    assert decisions['analytical']==target and stats['analytical'][1]<=TOL
    mae,balance,bad,*_=stats['smooth']
    passed=balance<=TOL and bad==0 and all(
        report['smooth'][1]<report[weak][1] and
        all(mae[j]<stats[weak][0][j] for j in (0,2)) for weak in ('held','uncapped'))
    for name in METHODS:
        wrong=sum(decisions[name][k][1]!=v[1] for k,v in safe.items())
        print('away from boundaries',name,wrong,'of',len(safe))
    print('smooth mechanical screen',passed)
    print('decision interpretation','inconclusive at boundary' if near else 'clear')
    print('PASS reference, prefix, deterministic reuse, restart and home controls')
    return pred,truth,stats,report


if __name__=='__main__':
    main()
