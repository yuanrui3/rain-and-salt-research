"""Constructed stamped film, partial wash and full release on a fixed grid."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'materials'))
from ice import evaluate,load_model

XY = np.indices((17,13)).reshape(2,-1).T - [8,6]
X,Y = XY.T
UV = (XY+[8.5,6.5])/[17,13]
NET = load_model()
EPS = 1e-12


def replay(wash_first, contact, end, parts, shift=0):
    z = np.where(Y>=0,.25,0.)
    imprint = ((X-shift)/6)**2+(Y/4)**2 <= 1
    record = False
    times = [(3,'wash'),(7,'stamp')] if wash_first else [(3,'stamp'),(7,'wash')]
    times += [(14,'clear'),(16,'evict')]
    for j in range(parts):
        start,stop = j*end/parts,(j+1)*end/parts
        for t,event in times:
            if start < t <= stop:
                if event=='stamp' and contact:
                    z[imprint] += .5
                    record = True
                if event=='wash':
                    z[X<=0] *= .5
                if event=='clear':
                    z.fill(0.)
                if event=='evict':
                    record = False
        elapsed = max(0,stop-max(8,start))
        z = np.maximum(0,z-elapsed/16)
    return z,record


def scalar(x,y,first,contact,end):
    if end>=14:
        return 0.
    base = 0. if y<0 else (.125 if x<=0 else .25)
    dose = 0.
    if contact and 4*x*x + 9*y*y <= 144:
        dose = .5 if first or x>0 else .25
    return max(0.,base+dose-(end-8)*.0625)


def shade(z,mask):
    r=evaluate(UV,z,100,mask,NET)
    np.testing.assert_allclose(np.linalg.norm(r[:,:3],axis=1),1.,rtol=0,atol=EPS)
    return r


def verify(end):
    targets=[]
    controls=[]
    for first in (False,True):
        for contact in (False,True):
            truth=np.array([scalar(x,y,first,contact,end) for x in range(-8,9) for y in range(-6,7)])
            mask=truth>0
            expected=shade(truth,mask)
            for parts in (1,2,4,8):
                z,record=replay(first,contact,end,parts)
                np.testing.assert_array_equal(z,truth)
                assert record==(contact and end<16)
                np.testing.assert_allclose(shade(z,mask),expected,atol=EPS,rtol=0)
            (targets if contact else controls).append(truth)
    np.testing.assert_array_equal(*controls)
    outside = 4*X**2 + 9*Y**2 > 144
    for z,c in zip(targets,controls):
        np.testing.assert_array_equal(z[outside],c[outside])
    a,b=targets
    if end==8:
        np.testing.assert_array_equal(b-a,.25*((~outside)&(X<=0)))
    if end>=14:
        assert not any(v.any() for v in targets+controls)
    return np.stack(targets)


def describe(end,states):
    a,b=states
    shared=(a>0)&(b>0)
    edge=(a>0)^(b>0)
    clear=(a==0)&(b==0)
    assert (shared+edge+clear).all()
    change=shade(b,b>0)-shade(a,a>0)
    material='NA NA'
    if shared.any():
        rough=abs(change[shared,3]).mean()
        normal=np.linalg.norm(change[shared,:3],axis=1).mean()
        material=f'{rough:.8f} {normal:.8f}'
    print(end,f'{(b-a).mean():.8f}',(b!=a).sum(),shared.sum(),edge.sum(),clear.sum(),material)


def faults(name,pred,truth,leak=False):
    wrong=(pred!=truth).sum()
    stale=((pred>0)&(truth==0)).sum()
    leaked=0
    for p,t in zip(pred,truth):
        y=shade(p,(p if leak else t)>0)
        leaked+=((t==0)&(abs(y-[0.,0.,1.,.09]).max(1)>EPS)).sum()
    assert wrong>0
    if name.startswith('stale'):
        assert stale>0
    assert (leaked>0)==leak
    print(name,wrong,stale,leaked)


def main():
    if not __debug__:
        raise SystemExit('Enable assertions')
    assert len(XY)==221 and len(set(map(tuple,XY)))==221
    results={t:verify(t) for t in (8,10,14,16)}
    np.testing.assert_array_equal(results[14],results[16])
    print('PASS 221 anchors, 64 replays, ordered contact, clear and eviction')
    print('seconds mean_signed_mm changed shared boundary clear roughness normal_distance')
    for t,z in results.items():
        describe(t,z)
    print('fault wrong_raw stale_clear post_mask_leak over 442 endpoints')
    faults('order-blind',np.repeat(results[8][:1],2,axis=0),results[8])
    shifted=np.stack([replay(w,True,8,1,1)[0] for w in (False,True)])
    faults('shifted',shifted,results[8])
    faults('stale',results[10],results[14])
    faults('stale-predicted-mask',results[10],results[14],True)


if __name__=='__main__':
    main()
