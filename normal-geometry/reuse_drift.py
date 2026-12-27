"""Energy partitions at the two quantization stages."""
from math import fsum
import numpy as np
from reuse_fields import stages


def vector(x):
    d = (x[:,0]-x[:,1])-(x[:,2]-x[:,3])
    sq = (d*d).sum(axis=-1)
    return sq.sum(axis=1),np.sqrt(sq.max(axis=1))>1e-12


def scalar(x):
    rows = []
    for panel in x.tolist():
        norms = []
        for sites in zip(*panel,strict=True):
            norms.append(fsum(fsum([a,-b,-c,d])**2 for a,b,c,d in zip(*sites,strict=True)))
        rows.append((fsum(norms),max(norms)>1e-24))
    energy,active = zip(*rows)
    return np.array(energy),np.array(active)


def share(e,m):
    return f'{e[m].sum()/e.sum():.10f}' if e.sum() else 'undefined'


def main():
    print('masks in order neither byte_only continuous_only both')
    print('stage channel energy shares present missing gained original_share_missing')
    for arm,fields in stages().items():
        continuous,byte = [fields[k][0][2] for k in ('continuous','byte')]
        label = continuous.astype(int)*2+byte
        print(arm,*np.bincount(label,minlength=4))
        for channel,section in [('normal',slice(3)),('rough',slice(3,4))]:
            first = None
            for kind in ('continuous','byte'):
                a,b = fields[kind]
                for i,step in enumerate(('raw','packed')):
                    e,active = vector(a[i][...,section])
                    other,check = scalar(b[i][...,section])
                    np.testing.assert_allclose(e,other,atol=1e-24,rtol=1e-9)
                    assert np.array_equal(active,check)
                    if first is None:
                        first,baseline = e,active
                        print('reference share on equal tiles',channel,share(first,continuous),share(first,byte))
                    missing = baseline&~active
                    print(kind+'_'+step,channel,f'{e.sum():.12g}',*(share(e,label==k) for k in range(4)),
                          active.sum(),missing.sum(),(active&~baseline).sum(),share(first,missing))


if __name__=='__main__':
    main()
