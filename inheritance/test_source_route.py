"""Check source identity and the reported probe table independently."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import numpy as np
import source_route as route


def run():
    raw = route.rollout.generate('train')
    x,b,probes = route.study.select(*raw)
    retained = np.flatnonzero((raw[1][:,3,2]>=1440)&(raw[1][:,3,2]<=3360))
    assert retained.tolist()==route.provenance(raw,(x,b,probes))
    text = Path(__file__).with_name('SourceRoute.md').read_text()
    for minutes in range(24,57,8):
        ids = np.flatnonzero(raw[1][:,3,2]==minutes*60)
        src = ids[[0,1,-2,-1]]
        pos = np.searchsorted(retained,src)
        def fmt(a):
            return ', '.join(map(str,a))
        assert f'| {minutes} | {fmt(pos)} | {fmt(src)} |' in text
    assert route.controls(raw,(x,b,probes))==[False,True,True]
    buf = StringIO()
    with redirect_stdout(buf):
        route.audit()
    rows = buf.getvalue().splitlines()
    assert rows[0].split()[1:]==list(map(str,probes))
    assert rows[1].split()[1:]==list(map(str,retained[probes]))
    for p,row in zip(('FF','CF'),rows[3:],strict=True):
        path,n,err = row.split()
        assert path==p and int(n)==4*len(retained) and 0<=float(err)<=1e-10
    print(buf.getvalue(),end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
