"""Join two contrasts and two shading channels from one audited training replay."""
from collections import Counter
from itertools import product
from math import fsum, sqrt
from pathlib import Path
import numpy as np
import influence
from storm_interval import calculate, sign

HERE = Path(__file__).resolve().parent
LABELS = 'LTH'
MODES = ('byte','continuous')
REFS = ('10s','2s')


def limits(n,x,y):
    assert 0 <= x <= n and 0 <= y <= n
    return max(0,x+y-n),min(x,y)


def inputs():
    # The existing trace checks the actual forcing, features and both references
    # row by row. Freeze pair identity from the ordered fixture before scoring.
    audit = influence.audit
    source = audit.fixture()
    z,e = source
    keys = tuple((i,z[2*i:2*i+2].tobytes(),e[2*i:2*i+2].tobytes()) for i in range(164))
    trace = audit.record()
    audit.check(trace,source)
    scores,images = trace[2:]
    arms = {}
    for (name,q,r,f),image in zip(scores,images[1:],strict=True):
        if name in ('main','both'):
            fields = influence.packing.channels(q,image)
            assert all(v.shape==(164,4,16,4) and np.isfinite(v).all() for v in fields)
            arms[name] = q,(r,f),fields
    assert set(arms)=={'main','both'}
    return keys,arms


def scalar(q,ref,field):
    def ice(x):
        return max(0.,-float(x[0]))
    wet,dry,wet_late,dry_late = map(ice,q)
    drift = abs((wet_late-wet)-(dry_late-dry))
    a,b = map(ice,ref)
    error = (abs(fsum((wet,-dry,-a,b)))+abs(fsum((wet_late,-dry_late,-a,b))))/2
    def magnitude(channels):
        return sqrt(fsum(((float(c)-float(a))-(float(d)-float(b)))**2
                         for j in range(16) for k in channels
                         for a,b,c,d in [field[:,j,k]])/16)
    return drift,error,magnitude([3]),magnitude(range(3))


def channel_scores(q,ref,field):
    physical = calculate(q,ref)
    d = influence.packing.drift(field)
    rough = np.sqrt(np.mean(d[:,:,3]**2,axis=1))
    normal = np.sqrt(np.mean(np.sum(d[:,:,:3]**2,axis=2),axis=1))
    return np.column_stack((physical[:,0],physical[:,2],rough,normal))


def checked_join(keys,columns,oracle):
    if len(columns)!=4 or len(set(keys))!=len(keys) or set(keys)!=set(oracle):
        raise ValueError('invalid key set')
    for col in columns:
        if tuple(key for key,value in col)!=keys:
            raise ValueError('order or key mismatch')
    result = {}
    for i,key in enumerate(keys):
        row = ''.join(col[i][1] for col in columns)
        if len(row)!=4 or any(c not in LABELS for c in row) or row!=oracle[key]:
            raise ValueError('unmatched classification')
        result[key] = row
    return result


def classify(keys,arms,ref,mode):
    raw = [(q,rs[ref],fields[mode]) for q,rs,fields in (arms['main'],arms['both'])]
    low,high = [channel_scores(*arg) for arg in raw]
    oracle = {}
    for i,key in enumerate(keys):
        x,y = [scalar(q[i],r[i],field[i]) for q,r,field in raw]
        assert max(abs(low[i]-x))<1e-12 and max(abs(high[i]-y))<1e-12
        oracle[key] = ''.join('L' if b-a < -1e-9 else 'H' if b-a > 1e-9 else 'T'
                              for a,b in zip(x,y,strict=True))
    columns = [tuple((key,LABELS[s+1]) for key,s in zip(keys,col,strict=True))
               for col in sign(high-low).T]
    return checked_join(keys,columns,oracle)


def reconcile(tally,ref,mode):
    raw = (influence.HERE/'influence.txt').read_text().splitlines()
    records = [s.split() for s in raw if s.startswith('joint '+mode+' ')]
    assert len(records)==27 and len({tuple(r[2:5]) for r in records})==27
    for _,_,d,r,n,v in records:
        assert sum(tally[d+a+r+n] for a in LABELS)==int(v)
    row, = [s.split() for s in (HERE/'storm_interval.txt').read_text().splitlines()
            if s.startswith(ref+' main ')]
    assert [sum(tally[d+a+r+n] for r,n in product(LABELS,repeat=2))
            for d,a in product(LABELS,repeat=2)]==list(map(int,row[2:11]))
    assert sum(tally.values())==164


def report(groups):
    yield 'D A rough normal 10s_byte 10s_continuous 2s_byte 2s_continuous'
    counts = {key:Counter(group.values()) for key,group in groups.items()}
    for name,tally in counts.items():
        reconcile(tally,*name)
    for row in product(LABELS,repeat=4):
        yield ' '.join([*row,*(str(counts[k][''.join(row)]) for k in product(REFS,MODES))])
    for ref,mode in product(REFS,MODES):
        t = counts[ref,mode]
        m = t['LLHH']+t['LHHH']
        assert t['LTHH']==0
        for a,n in [('L',36),('H',31)]:
            value = t['L'+a+'HH']
            lo,hi = limits(67,n,m)
            assert lo<=value<=hi
            yield f'pattern {ref} {mode} {a} {value} of {n} total 164 range {lo} {hi}'
    byte = groups['10s','byte']
    selected = {k for k,v in byte.items() if v=='LLHH'}
    common = sum(groups['10s','continuous'][k]=='LLHH' for k in selected)
    changed = sum(groups['2s','byte'][k]!='LLHH' for k in selected)
    yield f'primary {len(selected)} also_continuous {common} changed_reference {changed}'
    for mode in MODES:
        n = sum(groups['10s',mode][k]!=groups['2s',mode][k] for k in byte)
        yield f'changed_all {mode} {n}'


if __name__=='__main__':
    keys,arms = inputs()
    groups = {(r,m):classify(keys,arms,i,j) for i,r in enumerate(REFS) for j,m in enumerate(MODES)}
    print(*report(groups),sep=chr(10))
