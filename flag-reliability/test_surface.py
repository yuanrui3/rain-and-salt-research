"""Synthetic plane tests, including cancellation and tiny nonzero terms."""
from unittest.mock import patch
import numpy as np

from surface import direct, exact, integers, measure, interval_check
from spatial import squared


def example():
    z = np.zeros((3,2,2,2,2,3))
    z[1:,0,0,1,1,0] = -1
    z[2,:,0,1,:,0] += 1
    z[2,:,1,1,:,0] = [[1,-1],[1,1]]
    return z


def check_table():
    from itertools import product
    from check_surface import parse,table,HEADER,CHANNELS
    example = [HEADER]
    prior = []
    for step,fit,channel in product(('2','10'),('original','svd'),CHANNELS):
        scalar = channel=='frost'
        count = 1 if scalar else 64
        hits = '512 0 0 0' if scalar else '16384 16384 0 512'
        values = '1 1 1 0 0 .1 .1 .1' if scalar else '0 0 2 2 1 0 0 .2'
        example.append(f'{step} {fit} {channel} {count} {hits} {hits} {values}')
        key = 'interaction' if scalar else channel
        for case in ('exclusive','shared','smallest','largest'):
            slope = int(scalar and case in ('shared','largest'))
            prior.append(f'{step} adaptive {key} {case} 0 {slope} 0 0 0 0 0 0 0 agree')
    text = '\n'.join(example)
    assert len(list(table(parse(text,prior))))==6
    for a,b in [('16384','1000'),(' 512 16384',' 0 16384'),('.2','.3'),
                ('2 2 1 0 0 .2','2 2 0 0 0 .2'),('2 original','10 original')]:
        assert a in text
        try:
            parse(text.replace(a,b,1),prior)
        except AssertionError:
            continue
        raise AssertionError('missed altered row '+a)


def run():
    check_table()
    z = example()
    assert direct(z).tolist()==[[-2,2],[-2,-2]]
    signs,bands = measure(z)
    assert signs==(1,3,0,1)*2 and bands==(1.,1.,2.,1.)
    assert measure(z[...,:1])==(signs,bands)
    assert measure(z[...,::-1,:])==(signs,bands)
    assert measure(z[:,::-1])==(signs,bands)
    assert measure(z[:,:,::-1])==(signs,bands)
    repeated = np.repeat(z,5,axis=4)
    assert measure(repeated)==((5,15,0,1)*2,bands)
    tiny = z*2.**-90
    assert measure(tiny)[0]==(1,3,0,1,0,0,4,0)
    assert measure(z*0.)==((0,0,4,0)*2,(0.,)*4)
    nums,den = integers(np.array([0.,2.**-800,-1.25]))
    assert nums[1]*(1<<800)==den and nums[2]*4==-5*den
    # The wrong forecast shares an event across every site.
    for d,expected in [(10**10,0),(10**10-1,-1),(10**10+1,0)]:
        q,s = squared([0],[1],[1])
        assert interval_check(q,s,2*d)[2]==expected
    rng = np.random.default_rng(862)
    for width in (1,3):
        vals = rng.uniform(-1,1,(3,7,2,2,5,width))
        measure(vals)
    for wrong in (z[0],z[:,:,:,:1],z[...,:2],z[:,:0],z+np.nan):
        try:
            exact(wrong)
        except ValueError:
            continue
        raise AssertionError('missed invalid array')
    with patch('surface.direct',lambda data:np.zeros((2,2))):
        try:
            measure(z)
        except AssertionError:
            pass
        else:
            raise AssertionError('missed wrong scenario loss')
    print('PASS exact endpoint construction, strict and thresholded signs, widths, faults')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
