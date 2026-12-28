"""Exact set of loss decisions from noisy contrasts with persistent offsets."""
from hashlib import sha256
from pathlib import Path
from itertools import product
from contact_read import records

ROOT = Path(__file__).resolve().parent
PLAN = '5ac964cccd235e397dbc880cdd71b3140d1c96b794877b2e6cb6ffd44bb07ae9'
WINDOWS = {'all':tuple(range(13)),'sparse':(0,1,2,5,9)}
LABELS = ('never',*(str(i) for i in range(2,10)),'censored')


def possible(z,r,group,question,window):
    assert len(z)==13 and z[:2]==[0,0] and all(type(x) is int for x in z)
    assert type(r) is int and 0<=r<=10 and group in ('channel','reset')
    assert question in ('given','shared')
    scale = 2 if question=='given' else 4
    e,b = scale*r,scale*(10-r)
    selected = WINDOWS[window]
    def segment(t):
        return int(group=='reset' and t>=6)
    labels = set()
    # A trial last resolved second only constrains its suffix and baseline.
    for last in [None,*range(2,13)]:
        l,h = [-b,-b],[b,b]
        for t in selected:
            if t>=2 and last is not None and t<=last:
                continue
            radius = e+(0 if t<2 else 10)
            j = segment(t)
            l[j] = max(l[j],z[t]-radius)
            h[j] = min(h[j],z[t]+radius)
        if any(x>y for x,y in zip(l,h,strict=True)):
            continue
        if last in selected:
            i = segment(last)
            if z[last]+e-l[i]<=10 and z[last]-e-h[i]>=-10:
                continue
        labels.add('never' if last is None else 'censored' if last>=10 else str(last))
    return tuple(k for k in LABELS if k in labels)


if __name__=='__main__':
    assert __debug__ and sha256((ROOT/'ContactBiasLossPlan.md').read_bytes()).hexdigest()==PLAN
    print('case question group window residual count decisions')
    for name,(_,views) in records().items():
        z = [v[0] for v in views['signed']]
        for q,g,w,r in product(('given','shared'),('channel','reset'),WINDOWS,range(11)):
            labels = possible(z,r,g,q,w)
            assert labels
            print(name,q,g,w,r,len(labels),','.join(labels))
