"""Cross frost precision with mask source, retaining branch-level fields."""
from itertools import product
import numpy as np
from scores import verified


def evaluate(raw,packed,gates,material):
    if raw.ndim!=3 or raw.shape[1:]!=(2,2) or not len(raw):
        raise ValueError('expected pair, history, schedule')
    for v in (raw,packed,gates):
        if v.shape!=raw.shape or not np.all((0<=v)&(v<=1)):
            raise ValueError('invalid surface inputs')
    if not np.array_equal(gates[...,0],gates[...,1]):
        raise ValueError('coverage varies across schedules')
    if not np.array_equal(packed,np.floor(255*raw+.5)/255):
        raise ValueError('unexpected frost quantization')
    out = {}
    for byte,opened,model in product((False,True),(False,True),('neural','reference')):
        x = packed if byte else raw
        g = np.ones_like(gates) if opened else gates
        fields = material(x,g,model)
        assert fields.shape==raw.shape+(16,4)
        assert np.all(fields[g==0]==[0,0,1,.09])
        np.testing.assert_allclose(np.linalg.norm(fields[...,:3],axis=-1),1,
                                   atol=1e-12,rtol=0)
        for tag,indices in [('rough',slice(3,4)),('normal',slice(0,3))]:
            out[byte,opened,model,tag] = verified(fields[...,indices])
    return out
