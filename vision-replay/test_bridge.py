"""Small order checks against a hand sequence and O1c's invented ramp."""
from dataclasses import replace
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bridge import ordered,replay
from test_windows import fixture,run,A,S,MS,reject
from align import Camera,Prediction
from windows import Gap
from window_target import target


def main():
    x=[Camera(i,(100+i*50)*MS,(110+i*50)*MS,(120+i*50)*MS) for i in (0,1)]
    y=[Camera(i+9,(100+i*50)*MS,(110+i*50)*MS,(120+i*50)*MS) for i in (0,1)]
    z=[Prediction(i,i+9,(110+i*50)*MS,(120+i*50)*MS,(0,1,1,0),False) for i in (0,1)]
    assert list(ordered(x,y,z))==[('narrow',x[0]),('wide',y[0]),('model',z[0]),
                                  ('narrow',x[1]),('wide',y[1]),('model',z[1])]
    def points(w):
        return [p for _,p in replay(x,w,z,110*MS,200*MS) if p is not None]
    assert not isinstance(points(y)[1],Gap)
    assert points([y[0],replace(y[1],logged=170*MS+1)])[1].reason=='missing'
    reject(list,replay(x[::-1],y,z,110*MS,200*MS))
    rows=fixture()
    manual,_,_=run(rows)
    n,w,m=([v for k,v in rows if k==name] for name in ('narrow','wide','model'))
    def collect(predictions):
        emitted=[]
        trace=[]
        for slots,p in replay(n,w,predictions,A,A+S+55*MS):
            emitted.extend(slots)
            if p is not None:
                trace.append(p)
        return emitted,trace
    slots,trace=collect(m)
    assert slots==manual and target(slots[0],trace).value==103/256
    changed=m[:41]+[replace(r,lanes=(0,0,0,0)) for r in m[41:]]
    changed_slots,changed_trace=collect(changed)
    assert slots[0]==changed_slots[0] and target(changed_slots[0],changed_trace).value==0
    seen=[]
    try:
        for emitted,p in replay(n,w,changed+[changed[-1]],A,A+S+55*MS):
            seen.extend(emitted)
    except ValueError:
        assert seen[0]==slots[0]
    else:
        raise AssertionError('accepted duplicate')
    reject(target,slots[0],changed_trace)
    print('PASS stable ties, late arrival, manual order, suffix mutation, duplicate and distinct segments')


if __name__=='__main__':
    assert __debug__
    main()
