"""Guard against comparing rounded outputs, wrong signs or partial observations."""
import numpy as np
from lighting_boundary import same,delta,endpoints


def check():
    z=np.zeros((128,2,2,64,12))
    z[:,0,1]=2
    z[:,1,1]=.5
    y=np.full((128,64,12),1.5)
    same(y,y.copy())
    endpoints(z,y)
    bad=y.copy()
    bad[8,9,10]=np.nan
    for fn,a,b in [(same,y,np.nextafter(y,2.)),(same,y,y.astype('f')),
                   (same,np.array([0.]),np.array([-0.])),(delta,y,bad),
                   (endpoints,z[:100],y[:100]),(endpoints,z,-y),(endpoints,z,bad)]:
        try:
            fn(a,b)
        except ValueError:
            continue
        raise AssertionError('control accepted')


if __name__=='__main__':
    check()
    print('PASS bitwise, completeness and signed endpoint controls')
