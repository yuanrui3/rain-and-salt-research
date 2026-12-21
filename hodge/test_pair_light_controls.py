"""Invented intensities and normals. No intervention records."""
import numpy as np
from pair_light_controls import light, sample, scores, audit, comparison


def run():
    n = np.broadcast_to([0.,0.,1.], (2,221,3))
    r = np.full((2,221), .25)
    flat, counts = light(n,r)
    assert sum(counts)==0
    for invalid in (0., 1., -1., float('nan')):
        try:
            light(n,np.full_like(r,invalid))
        except ValueError:
            continue
        raise AssertionError(invalid)
    target = np.zeros_like(flat)
    target[1,...,:8] = .125
    target[1,...,8:] = .5
    edge = np.zeros_like(flat)
    edge[0,0,0,0] = 1.
    for width in (0,5):
        assert sample(edge,width).sum() == (width/80)**2
        for pred, ratios in ((target,(0,0)),(target[::-1],(1,2)),
                             (0*target,(1/np.sqrt(2),1))):
            stats = scores(target,pred,width)
            audit(target,pred,width,stats)
            for key,z in [('plane',.125),('outside',.5)]:
                np.testing.assert_allclose(stats[key], (z,z*ratios[0],z*ratios[1]))
        assert scores(target,target+.125,width)['plane']==(.125,.125,0.)
        assert scores(flat,flat,width)['outside']==(0.,0.,0.)
        stats['outside']=(0.,0.,0.)
        try:
            audit(target,pred,width,stats)
        except AssertionError:
            continue
        raise AssertionError('missed altered scores')
    assert [comparison(x,0) for x in (-2e-12,1e-12,2e-12)]==['win','tie','loss']


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
    print('PASS both widths, lamp groups, border, flat pair, offset, loss and reversal')
