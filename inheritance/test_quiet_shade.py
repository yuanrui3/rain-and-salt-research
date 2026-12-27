"""Compare directly evaluated frost codes in reverse order at each site."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import math
import numpy as np
import quiet_shade as a

s = a.fs.surface


def check():
    delta = a.differences()
    assert len(s.UV)==16
    for i,uv in enumerate(s.UV):
        values = s.evaluate(np.repeat(uv[None,:],4,axis=0),
                            np.array([109,108,108,109])/255.,100,
                            np.ones(4),s.MODEL,'neural')
        assert np.isfinite(values).all()
        for name,section in [('normal',slice(3)),('rough',slice(3,4))]:
            obs = delta[name][:,i]
            for n in range(102):
                j,k = (1,2) if n<100 else (0,1) if n==100 else (0,3)
                ref = values[k,section]-values[j,section]
                assert math.dist(ref,obs[n])<1e-12
                assert (math.hypot(*obs[n])>1e-12)==(n==100)
    buf = StringIO()
    with redirect_stdout(buf):
        a.report()
    assert buf.getvalue() in Path(__file__).with_name('QuietShade.md').read_text()
    for v in delta.values():
        rms = math.sqrt(math.fsum(math.hypot(*row)**2 for row in v[100])/16)
        assert format(rms,'.9g') in buf.getvalue()
    print(buf.getvalue(),end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
