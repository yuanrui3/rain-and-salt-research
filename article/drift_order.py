"""Order of material contrast drift on designed frost-code quadruples."""
from pathlib import Path
from hashlib import sha256
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0,str(ROOT/'shelter'))
import check as surface

PLAN = '09d1f1a04b8442ab9658d5d5f6b398f2c5ddec7bef4c528986ff462b4bd7e581'
TOL = 1e-12


def coordinates():
    return np.array([(k,i) for k in range(1,109) for i in range(218-2*k)])


def scores(bank,ki):
    k,i = ki.T
    dry,wet = bank[i],bank[i+k]
    early = wet-dry
    changes = (bank[i+2*k]-wet,bank[i+k+1]-dry,bank[i+2*k-1]-wet)
    return np.stack([np.sqrt(np.mean(np.sum((late-early)**2,axis=-1),axis=-1))
                     for late in changes])


def classify(gap):
    return (gap>TOL).astype(int)-(gap< -TOL).astype(int)


def cases():
    ki = coordinates()
    u = np.arange(218)/255.
    for mode in ('reference','neural'):
        bank = surface.material(u,np.ones_like(u),mode)
        assert bank.shape==(218,16,4)
        np.testing.assert_allclose(np.linalg.norm(bank[:,:,:3],axis=2),1,rtol=0,atol=1e-14)
        for name,x in [('normal',bank[:,:,:3]),('roughness',bank[:,:,3:])]:
            a,b,c = scores(x,ki)
            for label,other in [('B',b),('C',c)]:
                yield mode,name,label,ki,a,other


def main():
    assert __debug__ and sha256((HERE/'DriftOrderPlan.md').read_bytes()).hexdigest()==PLAN
    print('mode channel control probes agree tie reverse first_k first_i max_gap k i A other')
    for mode,name,label,ki,a,other in cases():
        gap = a-other
        status = classify(gap)
        rev = np.flatnonzero(status>0)
        first = ki[rev[0]] if len(rev) else ('-','-')
        idx = np.flatnonzero(gap>=gap.max()-TOL)[0]
        print(mode,name,label,len(ki),*(int((status==v).sum()) for v in (-1,0,1)),
              *first,f'{gap.max():.12e}',*ki[idx],f'{a[idx]:.12e}',f'{other[idx]:.12e}')


if __name__=='__main__':
    main()
