"""Crossed update times at fixed marginal probabilities."""
from math import sqrt
from fractions import Fraction as F
from patch_drift import read,light,np,ARMS


def aggregate(z):
    totals = [0]*4
    product = 0
    for wet,dry,a,b,c,d in z:
        errors = (a-b-wet+dry,a-d-wet+dry,c-b-wet+dry,c-d-wet+dry)
        totals = [s+x*x for s,x in zip(totals,errors)]
        product += (c-a)*(d-b)
    p,q,r,s = totals
    assert q+r-p-s==2*product
    return totals


def root(a,b):
    if a==b:
        return 'all' if a==0 else 'none'
    q = F(a,a-b)
    return q if 0<=q<=1 else 'none'


def fixtures():
    assert root(0,0)=='all' and root(1,1)=='none'
    assert root(0,2)==0 and root(2,0)==1 and root(1,-1)==F(1,2)
    assert aggregate([(1,3,2,6,2,6)])==[4]*4
    assert aggregate([(1,1,1,3,3,1)])==[4,0,0,4]


def run():
    fixtures()
    pred,ref = read()
    def table(field):
        return light(field,'float')[...,9:17].transpose(0,3,4,1,2).reshape(20992,-1)
    target = table(ref)
    assert target.shape==(20992,2)
    for g in (0,64):
        costs = {}
        for arm in ARMS:
            z = np.hstack([target,table(pred[arm])])
            if g:
                z = np.minimum(z,1/g)
            unit = max(float(v).as_integer_ratio()[1] for v in z.flat)
            def convert(v):
                a,b = v.as_integer_ratio()
                assert unit%b==0
                return a*(unit//b)
            ints = [list(map(convert,row)) for row in z.tolist()]
            assert np.array_equal(np.array(ints,dtype=float)/unit,z)
            raw = aggregate(ints)
            cells = [F(v,20992*unit**2) for v in raw]
            residual = z[:,2:].reshape(-1,2,2)-z[:,None,:2]
            four = residual[:,:,0,None]-residual[:,None,:,1]
            np.testing.assert_allclose(np.mean(four**2,axis=0).ravel(),list(map(float,cells)),
                                       rtol=1e-10,atol=1e-18)
            a,b,c,d = cells
            scores = [(a+d)/2,sum(cells)/4,(b+c)/2]
            costs[arm] = scores
            print(g,arm,*('%.12e'%v for v in cells),'RMS',*('%.12e'%sqrt(v) for v in scores))
        for k,h in [('both','main'),('both','coarse'),('main','coarse')]:
            diff = [a-b for a,b in zip(costs[k],costs[h])]
            r = root(diff[0],diff[2])
            gaps = [sqrt(a)-sqrt(b) for a,b in zip(costs[k],costs[h])]
            print(g,k,h,'root',r,'order',*[int(x>1e-10)-int(x< -1e-10) for x in gaps])


if __name__=='__main__':
    run()
