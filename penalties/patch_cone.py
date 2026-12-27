"""Finite witness for simultaneous light mixtures on the original forecasts."""
from fractions import Fraction as F
from patch_mixture import gram,light,read,np,combinations

IDS = [0,1,2,3,5,7,21,29]
UNITS = [286,5610,4904,7534,13794,22313,1303685,98641874]
SCALE = 10**8
BAND = F(1,10**12)


def search(q):
    d = np.sqrt(q.diagonal()+1e-12)
    a = (q+1e-12)/np.outer(d,d)
    x = np.ones(33)/33
    for _ in range(3000):
        u = x-.025*(a @ x)
        v = np.sort(u)[::-1]
        t = ((v.cumsum()-1)/np.arange(1,34)).max()
        x = np.maximum(u-t,0)
    p = x/d
    return p/p.sum()


def triple(q):
    best = (0,None)
    for ids in combinations(range(33),3):
        a = q[np.ix_(ids,ids)]
        p = np.linalg.solve(a,np.ones(3))
        p /= p.sum()
        if min(p)>0 and p @ a @ p<best[0]:
            best = (p @ a @ p,ids)
    return best


def exact(q,ids,units):
    assert len(set(ids))==len(ids)==len(units) and min(units)>0 and sum(units)==SCALE
    return sum(F(float(q[i,j]))*u*v for i,u in zip(ids,units)
               for j,v in zip(ids,units))/SCALE**2


def run():
    pred,_ = read()
    a,b = [gram(pred[k]) for k in ('both','main')]
    q = a-b
    p = search(q)
    assert np.flatnonzero(p).tolist()==IDS
    w = np.rint(p[IDS]*SCALE).astype(int)
    w[-1] = SCALE-w[:-1].sum()
    assert w.tolist()==UNITS
    value,ids = triple(q)
    print('triple',*ids,f'{value:.10e}')
    print('lights',*IDS)
    print('units',*UNITS)
    delta = exact(q,IDS,UNITS)
    assert delta < -BAND
    print('matrix',f'{float(delta):.10e}',f'{float(-delta-BAND):.10e}')
    for name,table in [('both',a),('main',b)]:
        response = light(pred[name],'float')[...,IDS] @ (w/SCALE)
        contrast = response[:,:,0]-response[:,:,1]
        drift = contrast[:,1]-contrast[:,0]
        score = np.mean(drift**2)
        assert abs(score-float(exact(table,IDS,UNITS)))<1e-18
        print(name,f'{score:.10e}')


if __name__=='__main__':
    run()
