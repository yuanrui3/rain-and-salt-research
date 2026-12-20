"""Independent arithmetic for the frozen material at the sixteen fixed sites."""
from itertools import product
from math import cos, sin, tanh, hypot, tau, fsum
from pathlib import Path
import sys
import numpy as np

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'shelter'))
import check as surface

WAVES = ((3.1,1.7),(-1.9,5.7),(7.9,-2.3),(6.4,8.2))
AMPLITUDES = (.44,-.32,.18,.26)
PHASE = np.random.default_rng(100).random(4)*tau
SITES = tuple(product((.125,.375,.625,.875),repeat=2))


def vector(u,v,f,gate,mode):
    a = [tau*(u*x+v*y)+offset for (x,y),offset in zip(WAVES,PHASE)]
    si,co = list(map(sin,a)),list(map(cos,a))
    if mode=='reference':
        ridge = tanh(3.2*fsum(c*z for c,z in zip(co,AMPLITUDES))+.9*(2*f-1))
        detail = [fsum(s*z*w[d]/hypot(*w) for s,z,w in zip(si,AMPLITUDES,WAVES))
                  *(.65+.73*(1-ridge*ridge)) for d in range(2)]
        detail.append(.68*ridge+.22*co[2]*si[0])
    elif mode=='neural':
        detail = si+co+[2*f-1]
        for suffix in ('1','2','3'):
            rows = surface.MODEL['w'+suffix].T
            biases = surface.MODEL['b'+suffix]
            assert len(rows)==len(biases) and rows.shape[1]==len(detail)
            detail = [bias+fsum(x*y for x,y in zip(row,detail)) for row,bias in zip(rows,biases)]
            if suffix!='3':
                detail = list(map(tanh,detail))
    else:
        raise ValueError(mode)
    x,y,r = [f*gate*min(1.5,max(-1.5,z)) for z in detail]
    n = .14*x,.14*y,1.
    return [q/hypot(*n) for q in n]+[max(.04,min(1.,.09+.42*f*gate+.16*r))]


def checked(frost,gates,mode):
    f,g = np.broadcast_arrays(np.asarray(frost,float),np.asarray(gates,float))
    np.testing.assert_array_equal(surface.UV,SITES)
    result = surface.material(f,g,mode)
    direct = np.array([[vector(u,v,x,y,mode) for u,v in SITES]
                       for x,y in zip(f.flat,g.flat)]).reshape(*f.shape,16,4)
    np.testing.assert_allclose(result,direct,rtol=0,atol=1.e-12)
    return result


def rms(fields,i):
    # Axes are schedule (8,16,24), history (WD,DW), site and channel.
    assert fields.shape==(3,2,16,4) and i in (1,2)
    a = fields[i]-fields[0]
    b = fields[:,0]-fields[:,1]
    drift = a[0]-a[1]
    np.testing.assert_allclose(drift,b[i]-b[0],rtol=0,atol=1.e-12)
    return np.sqrt(np.mean(drift[:,3]**2)),np.sqrt(np.mean(np.sum(drift[:,:3]**2,axis=-1)))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    for mode in ('reference','neural'):
        f = [[0.,.3],[.5,1.],[0.,.3]]
        y = checked(f,[1.,.8],mode)
        assert rms(y,2)==(0.,0.)
        assert min(rms(y,1))>0
        assert rms(checked(f,0.,mode),1)==(0.,0.)
    print('PASS 384 synthetic material vectors, signed differences and closed masks')
