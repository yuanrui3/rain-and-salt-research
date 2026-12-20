"""Exact support search and an independent dual bound for each lighting mixture."""
from itertools import combinations
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'sensitivity'))
import transfer as t

EPS = 1e-10


def dual(a, b):
    """Minimize a convex upper envelope for each of two signs."""
    # Each column is a separate optimization. An active line has slope -b.
    x = np.ascontiguousarray(a.T)
    y = np.ascontiguousarray(b.T)
    col = np.arange(x.shape[1])
    bounds = []
    for intercept in (x, -x):
        left, right = np.full(len(col),-1.), np.ones(len(col))
        for _ in range(48):
            point = (left+right)/2
            active = np.argmax(intercept-point*y,axis=0)
            decreasing = y[active,col]>0
            left[decreasing] = point[decreasing]
            right[~decreasing] = point[~decreasing]
        bounds.append(np.max(intercept-y*((left+right)/2),axis=0))
    return np.maximum(*bounds)


def maximize(a,b):
    """Maximize |p.a| - |p.b| row by row over probability vectors."""
    assert a.shape==b.shape and a.ndim==2
    n, width = a.shape
    pure = abs(a)-abs(b)
    rows = np.arange(n)
    first = np.argmax(pure,axis=1)
    second = first.copy()
    weight = np.ones(n)
    best = pure[rows,first]
    for i,j in combinations(range(width),2):
        bi,bj = b[:,i],b[:,j]
        flip = ((bi<0)&(bj>0)) | ((bj<0)&(bi>0))
        u = np.divide(bj,bj-bi,out=np.zeros_like(weight),where=flip)
        score = abs(u*a[:,i]+(1-u)*a[:,j])
        take = flip & (score>best)
        best[take] = score[take]
        first[take],second[take] = i,j
        weight[take] = u[take]
    p = np.zeros((n,width))
    p[rows,first] = weight
    p[rows,second] += 1-weight
    assert (p>=0).all() and np.all(np.count_nonzero(p,axis=1)<=2)
    t.check(p.sum(axis=1),1.)
    t.check(best,abs((p*a).sum(1))-abs((p*b).sum(1)))
    t.check(best,dual(a,b))
    return best,p


def decision(raw,lo,hi,c):
    assert c>=0 and lo<=hi+EPS
    if abs(raw)<=EPS:
        return 'raw_tie',0.
    margin = lo if raw>0 else -hi
    if margin>EPS:
        return 'robust', min(1.,(margin-EPS)/c) if c else 1.
    return ('reversed' if margin < -EPS else 'unresolved'),0.


def extremum(a,b,images,reference):
    """Return a maximum after checking both the dual and the original images."""
    width = a.shape[-1]
    values, weights = maximize(a.reshape(-1,width),b.reshape(-1,width))
    p = weights.reshape(a.shape)
    def rescore(frames):
        m = np.einsum('nhqsl,nsl->nhqs',frames,p)
        return (m[:,0,1]-m[:,1,1])-(m[:,0,0]-m[:,1,0])
    target = rescore(reference)
    first,second = (abs(rescore(x)-target) for x in images)
    t.check(values.reshape(first.shape),first-second)
    return values.mean()


def ranges(frame,target):
    # Prediction minus reference separately for each of the four branches.
    delta = frame-target
    widths = np.ptp(delta,axis=-1)
    pairwise = np.zeros_like(widths)
    for i,j in combinations(range(delta.shape[-1]),2):
        np.maximum(pairwise,abs(delta[...,i]-delta[...,j]),out=pairwise)
    t.check(widths,pairwise)
    return widths.sum(axis=(1,2)).mean()


def compare(key, arms, outputs, reference, previous):
    first,second = [outputs[x] for x in arms]
    a,img_a,c_a = first
    b,img_b,c_b = second
    raw = t.mae(a)-t.mae(b)
    hi = extremum(a,b,(img_a,img_b),reference)
    lo = -extremum(b,a,(img_b,img_a),reference)
    old,small,large = previous.pop(key)
    t.check(old,raw)
    assert lo-EPS<=small<=large<=hi+EPS and lo-EPS<=raw<=hi+EPS
    c = c_a+c_b
    label, radius = decision(raw,lo,hi,c)
    return ' '.join([*key,*(f'{x:.13f}' for x in (raw,lo,hi,c,radius)),label])


def run():
    prior = {}
    for line in (HERE.parent/'sensitivity'/'transfer.txt').read_text().splitlines():
        f = line.split()
        if f[0]=='cell' and f[1]!='step':
            prior[tuple(f[1:5])] = float(f[6])
    previous = {tuple(f[:4]):tuple(map(float,f[4:7])) for f in
                map(str.split,(HERE/'balanced.txt').read_text().splitlines()[1:])}
    assert len(prior)==36 and len(previous)==24
    replay = t.base.inputs()
    table = t.base.trial.fit(*t.base.trial.training())
    rows = []
    for step in (2,10):
        y = replay[step]
        states = dict(t.forecast(step,y),Replay=y)
        target = t.shade(t.study.material(y,'reference'))[0]
        truth = t.checked_contrast(target)
        assert target.shape==(512,2,2,64,12)
        grouped = {name:{} for name in t.GROUPS}
        for arm in t.ARMS:
            z = states[arm]
            surfaces = {'analytic':t.study.material(z,'reference'),
                        'table':t.base.trial.table_surface(z,t.study.IDS,table),
                        'neural':t.study.material(z,'neural')}
            for mode,material in surfaces.items():
                image = t.shade(material)[0]
                residual = t.checked_contrast(image)-truth
                for name,sl in t.GROUPS.items():
                    e = residual[...,sl]
                    t.check(t.mae(e),prior.pop((str(step),name,arm,mode)))
                    c = ranges(image[...,sl],target[...,sl])
                    grouped[name][arm,mode] = e,image[...,sl],c
        for name,sl in t.GROUPS.items():
            fixed = grouped[name],target[...,sl],previous
            for mode in t.MODES:
                key = (str(step),name,'forecast',mode)
                rows.append(compare(key,(('Combined',mode),('WeatherFlag',mode)),*fixed))
            for arm in t.ARMS:
                key = (str(step),name,'material',arm)
                rows.append(compare(key,((arm,'table'),(arm,'neural')),*fixed))
    assert len(rows)==24 and not prior and not previous
    print('step group family fixed raw lower upper C distance decision')
    print(*rows,sep='\n')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
