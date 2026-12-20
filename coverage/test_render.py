"""Synthetic interface and scalar checks before storm evaluation."""
import numpy as np
import measure
import independent as audit
from mask_scores import scores,mask


def test():
    q = np.zeros((164,4,2))
    q[...,0] = np.linspace(.2,-2.4,q[...,0].size).reshape(164,4)
    q[...,1] = np.array([.2,.75,.1,.95])
    byte = measure.S.packed(q)
    code,frost,gate = audit.inputs(q)
    assert np.array_equal(code,byte[...,0]) and np.array_equal(frost,byte[...,2])
    audit.close(mask(byte[...,0]),gate,1e-12)
    forced = byte[...,0].copy()
    forced[::2] = 0
    forced[1::2] = 255
    f = frost/255
    for mode in ('neural','analytic'):
        out,g = measure.render(f,forced,mode)
        raw = audit.shader(f,g,mode)
        audit.close(out,raw)
        assert (out[::2]==[0,0,1,.09]).all()
        assert np.any(out[1::2,...,3]>.09)
        base = np.tile(out[:,:2],(1,2,1,1))
        for col in (slice(3,4),slice(0,3)):
            stats,drift = scores(out[...,col],base[...,col])
            check,d = audit.manual(raw[...,col],base[...,col])
            audit.close(stats,check)
            audit.close(drift.reshape(-1,drift.shape[-1]),d)
    # The mask must affect the envelope without changing internal features.
    partial = np.full_like(forced,128)
    g = mask(partial)
    for mode in ('analytic','neural'):
        predicted,_ = measure.render(f,partial,mode)
        expected = audit.shader(f,g,mode)
        audit.close(predicted,expected)
        wrong = audit.shader(f*g,np.ones_like(g),mode)
        assert np.max(abs(expected-wrong)) > 1e-8
    print('PASS synthetic shader formulas, packed inputs, clipping and signed controls')


if __name__=='__main__':
    test()
