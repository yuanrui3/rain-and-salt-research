"""Read exact costs, retaining a separate numerical reconstruction check."""
from pathlib import Path
from hashlib import sha256
import numpy as np

FILE=Path(__file__).with_name('coupled-audit-switch-inputs.txt')
DIGEST='636e33ab1a4831aff68939e46c46316bd414e26b0f94fc262dfa527a7cca604e'

def stored(start):
    assert __debug__ and start in (512,640)
    raw=FILE.read_bytes()
    assert sha256(raw).hexdigest()==DIGEST
    lines=iter(raw.decode().splitlines())
    out={}
    for first in (512,640):
        for key,m in [('scalar',1),('reference',4),('neural',4)]:
            a=np.empty((128,2,m))
            for i in range(128):
                night,mode,*v=next(lines).split()
                assert int(night)==first+i and mode==key and len(v)==2*m
                a[i]=np.array(list(map(float.fromhex,v))).reshape(2,m)
                assert [float(x).hex() for x in a[i].flat]==v
            assert np.isfinite(a).all()
            if first==start:
                a.flags.writeable=False
                out[key]=a
    assert next(lines,None) is None
    return out
