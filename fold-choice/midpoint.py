"""Separate midpoint and schedule separation contributions to the scalar MAE."""
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
from itertools import islice
from unittest.mock import patch
import numpy as np
import feature_draw as fd


def sign(x):
    return (x>1e-9).astype(int)-(x< -1e-9).astype(int)


def check(a,b):
    np.testing.assert_allclose(a,b,rtol=0,atol=1e-11)
    np.testing.assert_array_equal(sign(np.asarray(a)),sign(np.asarray(b)))


def split(e):
    assert e.ndim==3 and e.shape[0]==e.shape[-1]==2 and np.isfinite(e).all()
    m=abs(e.mean(2))
    h=abs(e[:,:,1]-e[:,:,0])/2
    loss=np.maximum(m[:,None,:],h[None,:,:])
    # Independent endpoint construction preserves the signed centers and gaps.
    direct=np.empty_like(loss)
    for i in range(2):
        for j in range(2):
            for k,((x,y),(a,b)) in enumerate(zip(e[i],e[j],strict=True)):
                direct[i,j,k]=(abs(x+y+a-b)+abs(x+y-a+b))/4
    check(loss,direct)
    effect=np.array([(loss[1]-loss[0]).mean(),(loss[:,1]-loss[:,0]).mean()])
    old,via_h,via_m,new=direct.mean(2).ravel()
    check(effect,[(via_m-old+new-via_h)/2,(via_h-old+new-via_m)/2])
    absolute=np.mean(abs(e),axis=(1,2))
    check(absolute,[old,new])
    check(effect.sum(),absolute[1]-absolute[0])
    return np.r_[effect,absolute[1]-absolute[0],m[1].mean()-m[0].mean(),
                 h[1].mean()-h[0].mean(),m.mean(1),h.mean(1),absolute]


def tests():
    x=np.array([[[1.,3.]],[[4.,-2.]]])
    check(split(x),[-.5,1.5,1.,-1.,2.,2.,1.,1.,3.,2.,3.])
    check(split(x),split(x[:,:,::-1]))
    check(split(x[[0,0]])[:5],np.zeros(5))
    check(split(x[::-1])[:5],-split(x)[:5])


def residual(q,ref):
    depth=fd.base.S.mm(q)
    truth=fd.base.S.mm(ref)
    return depth[:,::2]-depth[:,1::2]-(truth[:,0]-truth[:,1])[:,None]


def run():
    tests()
    with redirect_stdout(StringIO()):
        x,fold,ref,_,controls=fd.study.inputs()
    archive=Path(__file__).with_name('feature-draw.txt').read_text().splitlines()
    older=(fd.base.P/'weather.txt').read_text().splitlines()
    mae={r[1]:float(r[6]) for r in map(str.split,older) if r[0]=='errors' and r[2]=='average'}
    coarse=split(np.stack([residual(controls['coarse'],ref)]*2))[[5,7,9]]
    assert abs(coarse[-1]-mae['coarse'])<1e-10
    scores=np.full((64,11),np.nan)
    for k,labels,_ in islice(fd.score.assignments(),4):
        if k==0:
            np.testing.assert_array_equal(labels,fold)
            q=fd.score.fit(x,ref,labels)
            control=split(np.stack([residual(state,ref) for state in q]))
            np.testing.assert_allclose(control[-2:],[mae['main'],mae['both']],rtol=0,atol=1e-10)
        for seed in range(18024,18040):
            i=4*(seed-18024)+k
            with patch.object(fd.study,'features',lambda x,t:fd.features(x,t,seed)):
                q=fd.score.fit(x,ref,labels)
            scores[i]=split(np.stack([residual(state,ref) for state in q]))
            row=archive[i+1].split()
            assert row[:2]==[str(seed),str(k)]
            check(scores[i,[2,9,10]],np.array(row[-3:],float))
    assert np.isfinite(scores).all()
    def fmt(v):
        return ' '.join(f'{x:.14f}' for x in v)
    print('coarse m h error',fmt(coarse))
    print('seed partition midpoint separation change delta_m delta_h m0 m1 h0 h1 mae0 mae1')
    print(18023,0,fmt(control))
    for i,row in enumerate(scores):
        print(18024+i//4,i%4,fmt(row))
    def counts(a):
        return [int((a==v).sum()) for v in (-1,0,1)]
    print('metric lower tied higher')
    for label,col in zip(['midpoint','separation','change','delta_m','delta_h'],scores.T[:5],strict=True):
        print(label,*counts(sign(col)))
    for i in range(2):
        print('m'+str(i)+'_vs_coarse_error',*counts(sign(scores[:,5+i]-coarse[2])))
    print('change cells midpoint_negative separation_negative opposing midpoint_larger tied separation_larger')
    for d in [-1,0,1]:
        a=scores[sign(scores[:,2])==d,:2]
        p,r=sign(a).T
        print(d,len(a),(p<0).sum(),(r<0).sum(),(p*r<0).sum(),
              *counts(sign(abs(a[:,1])-abs(a[:,0]))))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
