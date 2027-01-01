"""Synthetic support tests. Labels here are hand fixtures, never model inputs."""
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from support import Schedule, Image, Key, predict, bind, evaluate
from test_windows import fixture, S, MS
from slot_time import C, P, Q, clocks, hand


def must_fail(fn,*a,**kwargs):
    try:
        fn(*a,**kwargs)
    except ValueError:
        return
    raise AssertionError('invalid evidence accepted')


def scheduled():
    plan = Schedule('fixed',3*S,3)
    keys = tuple(Key(s,t,'ready',Image(i,i,i+10,t-4*MS,t,t-4*MS,t,t+55*MS))
                 for i,(s,t) in enumerate(plan.keys()))
    a,b,y = (tuple(zip(keys,v)) for v in ((1,1,0),(1,0,F(1,4)),(1,0,0)))
    def run(p=a,q=b,r=y,roster=keys,stop=23*S//4):
        return evaluate(plan,roster,p,q,r,13*S//4,15*S//4,stop,mode='instant')
    got = run()
    assert (got.brier,got.rate_delta(),got.recovery)==(F(5,16),F(1,2),(1,2))
    assert got.misses==(0,0) and got.obstructed==1 and len(got.paired)==3
    assert run(a[::-1],b[::-1],y[::-1])==got
    must_fail(run,a[::2],b[::2])
    must_fail(run,a[::2],b[::2],y[::2],keys[::2])
    must_fail(run,a+(a[1],))
    must_fail(run,r=y[:-1])
    must_fail(run,p=((keys[0],None),)+a[1:])
    for fake in (replace(keys[0],segment='different'),replace(keys[0],tick=3*S+1),
                 replace(keys[0],image=replace(keys[0].image,wide_end=3*S+1)),
                 replace(keys[0],image=replace(keys[0].image,wide=18)),
                 replace(keys[0],image=replace(keys[0].image,available=3*S+55*MS+1))):
        must_fail(run,p=((fake,1),)+a[1:])
    censored = run(r=(y[0],(keys[1],None),y[2]))
    assert censored.brier==F(-1,32) and censored.censored==('unlabeled',)
    assert run(stop=23*S//4-1).censored==('short observation',)
    assert run(r=((keys[0],None),)+y[1:]).rate_delta()==F(1,2)
    for i in (0,1):
        for status in ('short_history','missed','invalid','missing'):
            k = replace(keys[i],status=status,image=keys[i].image if status=='short_history' else None)
            roster = keys[:i]+(k,)+keys[i+1:]
            def without(rows):
                return rows[:i]+((k,None),)+rows[i+1:]
            result = run(without(a),without(b),without(y),roster)
            assert result.exclusions[i][:2]==(status,'unlabeled')
            if i==1:
                assert result.rate_delta() is None and result.brier==F(-1,32)
            else:
                assert result.rate_delta()==F(1,2)
    edge = evaluate(replace(plan,count=2),keys[:2],a[:2],b[:2],y[:2],
                    13*S//4,15*S//4,23*S//4,mode='instant')
    assert edge.censored==('outside schedule',)
    print('PASS regular roster, identity, duplicate, joint omission, input and label gaps')


PLAN = Schedule('variable',5*S,4)


def records(d6,d8,wide_tail=0,suffix=False,drop=None):
    def warp(i,name,row):
        # Independent form of the linear phase ramp. Cover only invented camera events.
        ms = d6 if i<=60 else d8
        dt = (ms*MS if i<=60 else d8*MS+(d6-d8)*MS*(100-i)//40)
        if name=='wide' and i==drop:
            return None
        if name=='model':
            if suffix and i>60:
                row = replace(row,lanes=(0,0,0,0))
            return replace(row,logged=row.logged+dt,eof=row.eof+dt)
        extra = wide_tail if name=='wide' and i==100 else 0
        return replace(row,sof=row.sof+dt,eof=row.eof+dt+extra,logged=row.logged+dt)
    events = fixture(last=100,transform=warp)
    sources = tuple(tuple(r for tag,r in events if tag==k) for k in ('narrow','wide','model'))
    return bind(PLAN,*sources,sources[-1][-1].logged)


def check():
    scheduled()
    def score(data,labels,mode='instant',limits=None,a=P,b=Q):
        keys = tuple(k for k,_ in data)
        streams = (tuple(zip(keys,rows)) for rows in (a,b,labels))
        return evaluate(PLAN,keys,*streams,C-1,C,9*S,mode=mode,limits=limits)
    before,after = (1,1,0,0),(1,0,0,0)
    for a,b in ((0,0),(24,24),(25,25),(49,49),(0,49),(49,0)):
        data = records(a,b)
        tick,actual,end = clocks(a,b)
        assert tuple(k.image.main_end for k,_ in data)==actual
        result = score(data,before if a<25 else after)
        assert (result.recovery,result.rate_delta(),result.brier)==hand(actual,end)
        assert hand(tick,end)==((2,3),F(-1,2),F(-1,2))
    print('PASS all six shifting-clock controls including one and three samples')
    data = records(24,24,2*MS)
    assert score(data,before).rate_delta()==F(-1,2)
    upper = score(data,before,'interval',(4*MS,2*MS))
    assert upper.censored==('ambiguous membership',) and upper.paired==(0,1,2,3)
    assert upper.exclusions[3]==('ambiguous membership',)
    assert score(records(24,24),before,'interval',(4*MS,0)).rate_delta()==F(-1,2)
    assert score(data,before,'interval').rate_delta() is None
    must_fail(score,data,before,'interval',(4*MS,0))
    lower = records(25,49)
    both = score(lower,(1,None,0,0),'interval',(4*MS,0))
    assert both.paired==(0,2,3) and 'ambiguous state' in both.censored
    must_fail(score,lower,after,'interval',(4*MS,0))
    changed = records(24,24,2*MS,suffix=True)
    def last(features):
        assert all(len(r)==3 and -2*S<r[0]<=0 for r in features)
        return F(features[-1][1])
    x,z = predict(data,last),predict(changed,last)
    assert x[:2]==z[:2] and x[2:]!=z[2:]
    missing = records(24,24,drop=80)
    assert [k.status for k,_ in missing]==['ready','ready','missing','short_history']
    out = score(missing,(1,1,None,0),a=(1,1,None,None),b=(1,0,None,None))
    assert out.paired==(0,1) and {'missing','short_history'}<=set(out.censored)
    print('PASS both clocks, unknown span, upper-edge and clearance ambiguity, suffix, missing camera')
    short = score(records(0,49),before,a=(1,1,1,0),b=(1,1,0,0))
    long = score(records(49,0),after,a=(1,0,0,0),b=(1,1,0,1))
    assert (short.false_positives,long.false_positives)==((1,0),(0,2))
    mean = (short.rate_delta()+long.rate_delta())/2
    pooled = sum(r.rate_delta()*len(r.recovery) for r in (short,long))/(
        len(short.recovery)+len(long.recovery))
    assert (mean,pooled)==(F(1,6),F(-1,4))
    print('PASS two manufactured events, equal event',mean,'pooled samples',pooled)


if __name__=='__main__':
    assert __debug__
    check()
