"""Reconstruct batches explicitly, then sum remaining steps."""
import numpy as np
import repair_work as rw


def batches(events,m):
    active = padded = 0
    for parity in (0,1):
        x = events[parity::2,:,2]
        ids = [1,4,2] if parity else [1,2,4]
        for late in (False,True):
            first = x[:,3]-480 if late else np.full_like(x[:,3],480.)
            for tag,durations in zip(ids+[8,8],[*x[:,:3].T,first,x[:,3]-first],strict=True):
                h = 10 if tag&m else 3600
                left = durations.copy()
                while np.any(left>0):
                    padded += len(left)
                    active += int(np.count_nonzero(left>0))
                    left -= h
    return active,padded


def check(e,k,cost,loss,front,picks):
    source = (rw.er.study.ROOT/'inheritance/EventRepair.md').read_text()
    for m in range(16):
        assert cost[m]==batches(e,m)[k]
        line, = [x for x in source.splitlines() if x.startswith('| '+rw.name(m)+' | ') and x.count('|')==6]
        assert abs(float(line.split('|')[2])/1000-loss[m])<5.01e-10
    # At each attainable budget keep minimum-error ties with lowest cost.
    def choose(limit):
        allowed = {i for i,n in enumerate(cost) if n<=limit}
        for i in tuple(allowed):
            if any(loss[i]-loss[j]>1e-9 for j in range(16) if cost[j]<=limit):
                allowed.remove(i)
        return min(allowed,key=lambda i:(cost[i],i))
    assert min(abs(x-y) for i,x in enumerate(loss) for y in loss[:i])>1e-9
    assert set(front)=={choose(n) for n in cost}
    assert picks==[choose(b*cost[0]) for b in (2,5,10,25)]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    from pathlib import Path
    from io import StringIO
    from contextlib import redirect_stdout
    out = StringIO()
    with redirect_stdout(out):
        rw.run(check)
    lines = out.getvalue().splitlines()
    report = Path(__file__).with_name('RepairWork.md').read_text()
    assert len(lines)==20
    for line in lines[:16]:
        m,a,p,x = line.split()
        assert f'| {m} | {int(a):,} | {int(p):,} | {x} |' in report.splitlines()
    for k in (0,1):
        assert lines[16+2*k]==f'{k} front None D WD PWD WDS PWDS'
        assert lines[17+2*k]==f'{k} budgets None None None None'
        counts = [int(line.split()[1+k]) for line in lines[:16]]
        assert min(counts[1:])==counts[8]>25*counts[0]
    print(out.getvalue(),end='')
