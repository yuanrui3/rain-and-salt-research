"""O1c hand clock fixture. Integer ns, one nominal slot and tiny counterexamples."""
from dataclasses import replace
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from align import Camera, Prediction
from windows import Window, SECOND as S, MS
from window_target import target

START=3*S
A=START+2*S


def fixture(last=60, offset=0, transform=None):
    # Camera availability at +5 ms ties the previous model at +55 ms.
    rows=[]
    for i in range(last+1):
        stamp=START+i*50*MS+offset
        cameras=[Camera(i+key,stamp-4*MS,stamp,stamp+5*MS) for key in (10,100)]
        model=Prediction(i+10,i+100,stamp,stamp+55*MS,(0.,i/128,(i+2)/128,1.),False)
        for name,record in zip(('narrow','wide','model'),(*cameras,model)):
            item=transform(i,name,record) if transform else record
            if item is not None:
                rows.append((name,item))
    return sorted(rows,key=lambda row:(row[1].logged,row[0]=='model'))


def run(rows,origin=A):
    state=Window(origin)
    receipts=[]
    points=[]
    for kind,r in rows:
        emitted,p=state.feed(kind,r)
        receipts.extend(emitted)
        if p is not None:
            points.append(p)
    return receipts,points,state


def reject(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError('accepted '+fn.__name__)


def shift(x,dt):
    extra={} if type(x) is Prediction else dict(sof=x.sof+dt)
    return replace(x,eof=x.eof+dt,logged=x.logged+dt,**extra)


def main():
    rows=fixture()
    slots,points,state=run(rows)
    a=slots[0]
    assert len(a.features)==40 and a.features[0][0]==-1950*MS
    assert a.features[-1]==(0,40/128,42/128) and a.current()==41/128
    assert a.anchor.capture==A and a.anchor.available==A+55*MS
    y=target(a,points)
    assert (y.status,y.value,y.count,y.overlap)==('complete',103/256,20,1)
    assert target(slots[-1],points).status=='censored'
    assert state.finish(A+2*S)==(type(a)(A+2*S,'censored'),)
    reject(state.feed,*rows[-1])
    prefix=[r for r in rows if r[1].logged<=A+55*MS]
    assert any(x.frame==51 for n,x in prefix if n=='narrow')
    assert run(prefix)[0]==[a]
    def future(i,n,x):
        return replace(x,lanes=(0,0,0,0)) if n=='model' and i>40 else x
    other,op,_=run(fixture(transform=future))
    assert other[0]==a and target(other[0],op).value==0
    assert run(fixture(last=40))[0]==[a]
    assert run(fixture(last=40)[3:])[0][0].status=='short_history'
    for dt,expected in ((50*MS-1,'ready'),(50*MS,'missed'),(50*MS+1,'missed')):
        # Keep the previous capture one ns before the slot in all three cases.
        def edge(i,n,x):
            return shift(x,dt-50*MS+1) if i==40 else x
        assert run(fixture(last=40,offset=50*MS-1,transform=edge))[0][0].status==expected
    for dt,expected in ((-10*MS-1,'short_history'),(-10*MS,'ready'),
                        (10*MS,'ready'),(10*MS+1,'short_history')):
        def phase(i,n,x):
            return shift(x,dt) if i>=40 else x
        got=run(fixture(last=41,transform=phase),origin=A+50*MS+dt)[0][0]
        assert got.status==expected,(dt,got.status)
    for kind in ('narrow','wide','model'):
        def missing(i,n,x):
            return None if i==20 and n==kind else x
        obs=run(fixture(80,transform=missing))[0]
        assert [s.status for s in obs]==['short_history','short_history','ready']
    def modify(i,n,x):
        return replace(x,big=True) if n=='model' and i>=41 else x
    changed,cp,_=run(fixture(transform=modify))
    assert changed[0]==a and target(changed[0],cp).status=='gap'
    def invalid(i,n,x):
        return replace(x,valid=False) if i==40 and n=='model' else x
    assert run(fixture(transform=invalid))[0][0].status=='invalid'
    def late(i,n,x):
        return replace(x,logged=x.eof+55*MS+1) if n=='wide' and i==40 else x
    assert run(fixture(last=40,transform=late))[0][0].status=='missing'
    def tail(i,n,x):
        return shift(x,1) if i==60 else x
    moved,mp,_=run(fixture(transform=tail))
    ty=target(moved[0],mp)
    assert ty.count==19 and ty.value==51/128
    # A terminal invalid sample is an observed gap, not a truncation.
    for kind in ('wide','model'):
        def cutoff(i,n,x):
            if i==60 and n==kind:
                return None if n=='wide' else replace(x,valid=False)
            return x
        ts,tp,_=run(fixture(transform=cutoff))
        assert ts[0]==a and target(ts[0],tp).status=='gap'
    for latency,widen,started in ((48,0,1),(44,0,0),(44,3,1),(46,0,1)):
        def asynchronous(i,n,x):
            if n=='model':
                return replace(x,logged=x.eof+latency*MS)
            return replace(x,sof=x.sof-widen*MS) if n=='wide' else x
        ts,tp,_=run(fixture(transform=asynchronous))
        check=target(ts[0],tp)
        assert check.value==y.value and check.overlap==0 and check.started_by_decision==started
    reject(run,[rows[0],*rows])
    reject(run,[rows[2],rows[0]])
    reject(target,a,op)
    reject(target,a,points[:45]+points[46:])
    reject(target,a,points[:45]+op[45:])
    print('PASS causal history, cadence, gaps, reset, immutability and separate target checks')


if __name__=='__main__':
    assert __debug__
    main()
