"""Covariance replay of both phase couplings."""
import numpy as np
from panel_phase import scores, variance
from score import observations


def replay(field):
    # Assemble independent projections. All three dual vectors have norm² 10/9.
    x,y,z = np.moveaxis(field,-1,0)
    lamps = (x+z,z-x/2+np.sqrt(.75)*y,z-x/2-np.sqrt(.75)*y)
    true = field[:,0]-field[:,1]-field[:,2]+field[:,3]
    raw = (true**2).sum()/2624
    extra = np.zeros(2)
    signs = (1,-1,-1,1)
    for l in lamps:
        q = np.mod(l*255/np.sqrt(2),1)
        for i,a in enumerate(signs):
            for j,b in enumerate(signs):
                value = (np.minimum(q[:,i],q[:,j])-q[:,i]*q[:,j]).mean()
                extra[0] += a*b*value
                if i//2 == j//2:
                    extra[1] += a*b*value
    return raw+extra*10/(9*255**2)


def main():
    case = np.array([3.25,1.75,3.25,1.75])
    assert variance(case,[1,-1,-1,1]) == 0
    assert 2*variance(case[:2],[1,-1]) == .5
    for arm,frost,a,b in observations():
        raw,default,shared,separate = scores(a)
        np.testing.assert_allclose(replay(b),[shared,separate],rtol=0,atol=1e-14)
        assert raw < shared < separate
    print('PASS shared and separate threshold covariances and repeated-pair control')


if __name__ == '__main__':
    main()
