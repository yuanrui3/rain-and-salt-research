"""Cross-check feasible settings using independently masked hand derivatives."""
from clip_sweep import inputs,identity,evaluate,intervals,best,RINGS,HIGH,GAINS,EPS,np
from panel_reference import ordinary,reference


def confirm(y,jac,raw,hand,g):
    assert np.array_equal(g*y<1,g*raw<1)
    direct = []
    for a,b in zip(raw,hand):
        keep = b[g*a<1]
        direct.append(g*np.linalg.svd(keep,compute_uv=False)[-1]/np.sqrt(8) if len(keep)>=3 else 0.)
    values = evaluate(y,jac,g)
    np.testing.assert_allclose(values,direct,rtol=1e-7,atol=1e-7)
    return float(values.min())


def run():
    x,y,jac = inputs()
    raw = ordinary(x)[:,1:].reshape(y.shape)
    hand = reference(x,True)[:,1:].reshape(jac.shape)
    discrete,continuous = [],[]
    for j,angle in enumerate(RINGS):
        a,b = y[:,j],jac[:,j]
        def checked(g):
            return confirm(a,b,raw[:,j],hand[:,j],g)
        for g in GAINS:
            assert np.min(abs(g*a-1))>EPS
            discrete.append((checked(g),angle,g))
        count,rows = intervals(a,b)
        print('ring',angle,'thresholds',count,'intervals',len(rows))
        for peak,lo,hi,k in best(rows):
            use = float(hi if hi==HIGH else (lo+99*hi)/100)
            assert lo<use<hi or use==hi==HIGH
            distance = np.min(abs(use*a-1))
            assert distance>0
            attained = checked(use)
            np.testing.assert_allclose(attained,peak*use/float(hi),rtol=1e-7,atol=1e-7)
            print('interval','%.11f'%float(lo),'%.11f'%float(hi),'limit','%.10f'%peak,*identity(k))
            print('feasible','%.11f'%use,'score','%.10f'%attained,'margin','%.9e'%distance)
            continuous.append((peak,angle,float(hi)))
    for name,rows in [('grid',discrete),('sweep',continuous)]:
        for v,angle,g in best(rows):
            print(name,angle,'%.11f'%g,'%.10f'%v)
    print('ratio %.9f'%(max(continuous)[0]/max(discrete)[0]))


if __name__=='__main__':
    run()
