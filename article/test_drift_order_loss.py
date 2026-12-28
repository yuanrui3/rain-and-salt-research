"""Check occurrence identities independently of group summaries."""
from collections import Counter
from fractions import Fraction as F
import numpy as np
from drift_order_loss import HERE,kind,losses,predictions,decoded,MODES,FINE,name
from drift_order_pairs import get_fields


def delta(y):
    return (y[:,:,2]-y[:,:,0])-(y[:,:,3]-y[:,:,1])


def rms(y):
    d = delta(y)
    return np.sqrt(np.einsum('ijkl,ijkl->ij',d,d)/16)


for values,why in [([1,0,1,0],'schedule'),([1,1,0,0],'history'),
                   ([1,2,3,4],'cancel'),([1,2,3,4+2**-42],'tolerance')]:
    assert kind(np.array(values,dtype=float).reshape(4,1))==why
raw = (HERE/'drift-order-fixed.txt').read_text().splitlines()
lost,new = losses()
_,support = get_fields()
for k,x,flags in predictions():
    old = rms(x)
    for j,(cfg,y) in enumerate(decoded(x)):
        after = rms(y)
        vanished = set(zip(*np.nonzero((old>1e-12)&(after<=1e-12)),strict=True))
        assert not np.any((old<=1e-12)&(after>1e-12)) and not new[cfg]
        assert vanished=={(a,i) for t,a,i in lost[cfg] if t==k}
        if cfg!='half':
            fields = raw[1+8*k+j].split()
            assert fields[0]==str(k) and tuple(map(int,fields[1:3]))==cfg
            assert list(map(int,fields[13:15]))==[sum(b==a for b,i in vanished) for a in range(2)]
        for a,i in vanished:
            why,opened,mag = lost[cfg][k,a,i]
            assert opened==support[i] and abs(mag-old[a,i])<1e-16
            u,v,w,z = y[a,i]
            assert all(F(float(e))-F(float(h))==F(float(f))-F(float(g))
                       for e,h,f,g in zip(w.flat,u.flat,z.flat,v.flat,strict=True))
            if np.array_equal(u,w) and np.array_equal(v,z):
                assert why=='schedule'
            else:
                assert np.array_equal(u,v) and np.array_equal(w,z) and why=='history'
assert set(lost[FINE])==set(lost[1,16])==set(lost[8,12])
assert set(lost['half'])<set(lost[FINE])
assert Counter(i for k,a,i in lost[FINE])=={5:11,55:19}
lines = (HERE/'drift-order-loss.txt').read_text().splitlines()
assert len(lines)==46
for line,cfg in zip(lines[1:10],MODES,strict=True):
    cells = line.split()
    data = lost[cfg]
    counts = Counter(row[0] for row in data.values())
    assert cells[0]==name(cfg)
    assert list(map(int,cells[1:10]))==[len(data),sum(a==0 for k,a,i in data),
        sum(a==1 for k,a,i in data),len(set(i for k,a,i in data)),
        counts['schedule'],counts['history'],0,0,sum(v[1]==2 for v in data.values())]
    peak = max(v[2] for v in data.values())
    assert int(cells[11])==min(i for (k,a,i),v in data.items() if v[2]==peak)
    assert float(cells[10])==float(f'{peak:.12e}') and cells[12]=='0'
for line in lines[11:15]:
    a,b,*counts = line.split()
    ids = {name(s):set(lost[s]) for s in MODES}
    assert list(map(int,counts))==[len(ids[a]&ids[b]),len(ids[a]-ids[b]),len(ids[b]-ids[a])]
for key,line in zip(sorted(lost[FINE]),lines[16:],strict=True):
    k,a,i = key
    why,n,mag = lost[FINE][key]
    assert line.split()==[str(k),('main','both')[a],str(i),why,str(n),f'{mag:.12e}']

doc = (HERE/'DriftOrderLoss.md').read_text()
for i in (5,55):
    entries = [v for (k,j,p),v in lost[FINE].items() if i==p]
    support, = {v[1] for v in entries}
    assert f'| {i} | {len(entries)} | {support} | {max(v[2] for v in entries):.6e} |' in doc
assert '1468 of 1471' in doc and '397 and one' in doc
assert not any(k==0 for k,j,i in lost[FINE])
assert {i for k,j,i in lost['half']}=={5}
