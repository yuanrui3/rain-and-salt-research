"""Check sensitivity to tilt units in an otherwise identical design."""
import io,runpy,contextlib
from pathlib import Path
import numpy as np
assert __debug__
with contextlib.redirect_stdout(io.StringIO()):
    ns=runpy.run_path(str(Path(__file__).with_name('rings.py')))
for p in (4,16,64):
    for d in (.01,.1,1,10):
        m=ns['make']([37-d,37,37+d],p)
        a=ns['ranks'](m)
        k=m.copy()
        k[:,3:]*=np.pi/180
        assert np.array_equal(m[:,:3],k[:,:3])
        b=ns['ranks'](k)
        assert a==b
        for j in (m,k):
            norm=lambda x:np.linalg.svd(x,compute_uv=False)[0]
            assert abs(max(norm(j[:,:3]),norm(j[:,3:]))-norm(j))<1e-13
        assert abs(norm(k)/norm(m)-1)<1e-13
        print(p,d,a,b,'relative threshold factor',norm(k)/norm(m))
