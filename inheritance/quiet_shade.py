"""Carry the selected quiet window into a fixed neural material."""
import numpy as np
import quiet_limit as limit

fs = limit.q.fs


def differences():
    rime = np.asarray(limit.trace(99)[0][:102]).ravel()
    z = np.column_stack((np.full_like(rime,-2.),rime))
    gate = fs.surface.smooth((fs.surface.packed(z)[:,0]/255.-.04)/.9)
    assert (gate==1).all()
    a = fs.render(z,gate)
    return {k:a[k][::2]-a[k][1::2] for k in ('rough','normal')}


def report():
    for name,delta in differences().items():
        d = np.linalg.norm(delta,axis=-1)
        assert d.shape==(102,16)
        print(name,'steps',*np.flatnonzero((d>1e-12).any(axis=1)))
        print('at 100',int(sum(d[100]>1e-12)),format(np.mean(d[100]**2)**.5,'.9g'))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
