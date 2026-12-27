"""Enumerate exposure intervals on a fixed synthetic specular fixture."""
from fractions import Fraction as F
from patch_panel import np,score,points,load_model,MODES,PHASES,response,derivative,RINGS,EPS

GAINS = (1/16,1/4,1,4,16,64)
LOW,HIGH = F(1,16),F(64)


def inputs():
    model = load_model()
    x = np.vstack([points(model,m) for m in MODES])
    assert x.shape==(384,3)
    y = response(x)[:,1:].reshape(-1,4,8)
    jac = derivative(x)[:,1:].reshape(-1,4,8,3)
    assert np.isfinite(jac).all() and np.min(y)>0
    return x,y,jac


def identity(k):
    mode,b,p,i = np.unravel_index(k,(2,3,4,16))
    return MODES[mode],33+b,PHASES[p],int(i)


def evaluate(y,jac,g):
    active = g*y<1
    z = score(np.where(active[...,None],g*jac,0.))
    z[active.sum(axis=1)<3] = 0.
    return z


def intervals(y,jac):
    events = {}
    for p,v in np.ndenumerate(y):
        t = 1/F(float(v))
        if LOW<=t<=HIGH:
            events.setdefault(t,[]).append(p)
    assert LOW not in events and HIGH not in events
    edges = sorted([LOW,*events,HIGH])
    keep = float(LOW)*y<1
    current = evaluate(y,jac,float(LOW))/float(LOW)
    result = []
    for left,right in zip(edges,edges[1:]):
        for i,j in events.get(left,[]):
            assert keep[i,j]
            keep[i,j] = False
            if keep[i].sum()<3:
                current[i] = 0.
            else:
                current[i] = score(np.where(keep[i,:,None],jac[i],0.))
        if np.any(keep.sum(axis=1)<3):
            assert current.min()==0
            break
        mid = float((left+right)/2)
        assert left<F(mid)<right
        assert np.array_equal(keep,y*mid<1)
        np.testing.assert_allclose(evaluate(y,jac,mid),current*mid,rtol=1e-7,atol=1e-7)
        k = int(current.argmin())
        result.append((float(right)*current[k],left,right,k))
    assert result
    return len(events),result


def best(rows):
    peak = max(r[0] for r in rows)
    return sorted([r for r in rows if peak-r[0]<=EPS],reverse=True)
