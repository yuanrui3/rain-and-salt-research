"""Toy material and damaged record checks, without replay or experiment inputs."""
import numpy as np
from registered import PIXELS, UV, encode_set, validate, predictions, from_keys, checked


def run():
    y,x = np.mgrid[:128,:128]/128
    keys = np.array([np.stack((x*f/9,y*f*f/8,.1+.3*f+.1*x*y*f**3),axis=-1)
                     for f in np.arange(16)/15])
    stamp,records = encode_set(4,keys)
    validate(stamp,4,PIXELS,records)
    swapped = list(records)
    swapped[1],swapped[2] = (records[1][0],records[2][1]),(records[2][0],records[1][1])
    bad = (records[0][0],bytes([records[0][1][0]^1])+records[0][1][1:])
    damaged = [(5,PIXELS,records),(4,PIXELS[::-1],records),(4,PIXELS[:-1],records),
               (4,PIXELS,records[:-1]),(4,PIXELS,records[::-1]),(4,PIXELS,swapped),
               (4,PIXELS,(bad,*records[1:])),(4,PIXELS,records+records[:1])]
    for args in damaged:
        with np.testing.assert_raises(ValueError):
            validate(stamp,*args)
    for j,(u,v) in enumerate(UV):
        assert (u*128-.5,v*128-.5)==(8+16*(j%8),8+16*(j//8))
    f = np.r_[np.arange(31)/30,[.367,.001,.9999999,.56789]]
    samples = dict(predictions(4,keys,stamp,records,f))
    assert len(samples)==6
    for p,audit,repairs in samples.values():
        assert p.shape==audit.shape==(len(f),64,4) and repairs==(0,0)
    clear = samples['uncompressed'][0]
    np.testing.assert_allclose(clear[...,0],f[:,None]*(UV[:,0]-.5/128)/9,atol=1e-14,rtol=0.)
    np.testing.assert_allclose(clear[:31:2,:,1],(np.arange(16)[:,None]/15)**2*
                               (UV[:,1]-.5/128)/8,atol=1e-14,rtol=0.)
    for value in [np.nan,-1e-10,1.0001]:
        with np.testing.assert_raises(ValueError):
            from_keys(keys,np.array([value]))
    a = np.array([[[0.,2.,1.1],[.1,.2,-.1]]])
    assert checked(a,a)[2]==(1,2)
    with np.testing.assert_raises(AssertionError):
        checked(a,a[:,::-1])
    print('PASS registration, eight damaged records, six readers and continuous levels')


if __name__=='__main__':
    run()
