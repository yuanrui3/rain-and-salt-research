"""Only the fixed duration grid in WindowPlan.md. k=8 is a control."""
from math import log
import numpy as np
import study
import trailing
import window_check as check
from window_scores import INDICES,scores,counts,direction


def saved(k):
    seconds = {'A':450*k,'B':7200-450*k}
    prefix = []
    for order in ('AB','BA'):
        z = np.array([[-12.,.25]])
        for event in order:
            z = study.step(z,event,seconds[event])
        prefix.append(z[0])
    both = np.stack(prefix)
    return np.vstack([study.step(both.copy(),'C',2400,n) for n in (1,4)])


def sample(k,z,t):
    assert -120<=t<=0
    out = study.step(z.copy(),'C',120+t)
    study.same(out,[check.state(k,i,t) for i in range(4)])
    return .85*out[:,1]


def crossings(k,z):
    events = []
    for i,v in enumerate(255*sample(k,z,0)):
        for j in range(255):
            t = 3600/.55*log(v/(j+.5))
            if min(abs(t-p) for p in (-120,-90,0))<=1e-8:
                raise ValueError(f'k={k}, near endpoint threshold')
            if -120<t<0:
                study.same(255*sample(k,z,t)[i],j+.5)
                events.append((t,i,j))
    oracle = check.boundaries(k)
    for (a,i,j),(b,m,n) in zip(sorted(events),oracle,strict=True):
        assert (i,j)==(m,n) and abs(a-b)<=1e-7
    return [t for t,_,_ in events],sorted({-120.,0.,*(v[0] for v in oracle)})


def measure(k,mode,model,control=None):
    z = saved(k)
    copy = z.copy()
    times,bounds = crossings(k,z)

    def image(t,byte=False):
        f = sample(k,z,t)
        if byte:
            f = np.rint(255*f)/255
        m = np.stack([study.evaluate(study.UV,x,0,1,model,mode) for x in f])
        return study.shade(m).reshape(4,64)

    close = image(0)
    result,oracle = {},{}
    for h in trailing.WIDTHS:
        b,c = trailing.integrate(h,times,image,lambda t:image(t,True))
        actual = b,c,close
        truth = check.fields(k,mode,h,bounds)
        study.same(actual,truth)
        if h==0:
            assert np.array_equal(close,c)
        if k==8:
            for field,prior in zip(actual,control[h][:3],strict=True):
                a1,b1,a4,b4 = field
                study.same((a4-b4)-(a1-b1),prior)
        for name,i in (('close',2),('matching',1)):
            result[h,name] = scores(b-actual[i])
            oracle[h,name] = check.verify_scores(truth[0]-truth[i],result[h,name])
    check.audit_direction(oracle,result)
    assert np.array_equal(copy,z)
    return result


def run():
    if not __debug__:
        raise RuntimeError('enable assertions')
    old = trailing.measure()
    model = study.load_model()
    for mode in old:
        measure(8,mode,model,old[mode])
    for mode in old:
        rows = {}
        for k in INDICES:
            result = measure(k,mode,model)
            for (h,name),values in result.items():
                print(mode,k,h,name,*(f'{x:.15e}' for x in values))
            rows[k] = tuple(tuple(direction(result[120,t][i]-result[90,t][i])
                                  for t in ('close','matching')) for i in (0,1))
            print(mode,k,'directions',*rows[k][0],*rows[k][1])
        tables,joint = counts(rows)
        print(mode,'interaction',*tables[0])
        print(mode,'pooled',*tables[1])
        print(mode,'original',*joint)


if __name__=='__main__':
    run()
