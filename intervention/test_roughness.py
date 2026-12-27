"""Independent direct enumeration of all source passes and all decoded pass counts."""
from pathlib import Path
import numpy as np
from roughness import census


def oracle(fmt):
    n=65537
    x=np.arange(n)/65536
    if isinstance(fmt,int):
        y=np.rint(x*fmt).astype(np.int64)
        limit=fmt//4096
    else:
        y=(x.astype(np.float16 if fmt=='binary16' else np.float32).astype(np.float64)*65536).astype(np.int64)
        limit=16
    code,index,count=np.unique(y,return_inverse=True,return_counts=True)
    index=index.reshape(-1)
    # Each mixed group must contain a pass, so it suffices to list
    # all pairs within 16 indices in either direction.
    both=passed=0
    # In sorted order the code index advances by at most one per
    # grid point. Offset by 16 so every passing pair fits in 33 columns.
    index=index.astype(np.int64)
    packed=np.zeros(33*len(code),dtype=np.int64)
    for k in range(-16,17):
        i=np.arange(max(0,-k),min(n,n-k))
        j=i+k
        both+=int((abs(y[i]-y[j])<=limit).sum())
        passed+=len(i)
        delta=index[j]-index[i]
        assert np.max(abs(delta))<=16
        np.add.at(packed,index[i]*33+16+delta,1)
    keys=np.flatnonzero(packed)
    ok=packed[keys]
    first=keys//33
    second=first+keys%33-16
    total=count[first]*count[second]
    fail=total-ok
    assert np.all(fail>=0)
    pure=(fail==0)
    assert np.all(total[pure]==ok[pure])
    # The furthest pair in each visited rectangle passes precisely
    # when every member passes. Unvisited groups have no passing pair.
    hi=np.cumsum(count)-1
    lo=hi-count+1
    span=np.maximum(hi[first]-lo[second],hi[second]-lo[first])
    assert np.array_equal(span<=16,pure)
    if fmt==65535:
        assert np.array_equal(y,np.arange(n)-(np.arange(n)>32768))
        ambiguous=set(zip(code[first[~pure]],code[second[~pure]]))
        assert ambiguous=={(32768,32752),(32752,32768),(32768,32784),(32784,32768)}
        assert np.all(ok[~pure]==1) and np.all(fail[~pure]==1)
        assert passed-both==2*(65521-16)
    safe_pass=int(total[pure].sum())
    safe_fail=n*n-int(total.sum())
    abstain=int(total[~pure].sum())
    assert safe_pass+safe_fail+abstain==n*n
    decoded=int((np.searchsorted(y,y+limit,'right')-np.searchsorted(y,y-limit,'left')).sum())
    return len(code),n*n-passed,passed-both,decoded-both,abstain,int(np.minimum(ok,fail).sum())


def verify(text):
    table=[]
    for fmt,label in [('binary32','Binary32'),('binary16','Binary16'),(255,'UNORM8'),(65535,'UNORM16')]:
        result=oracle(fmt)
        assert result==census(fmt),(fmt,result)
        distinct,exceeds,fp,fn,mixed,forced=result
        assert f'{exceeds:,} exceed' in text and f'{65537**2:,} ordered pairs' in text
        if fmt=='binary16':
            assert f'{fp+fn:,} errors, just {fp+fn-forced:,} more' in text
        table.append(f'| {label} | {distinct:,} | {fp:,} | {fn:,} | {mixed:,} | {forced:,} |')
        print('PASS',fmt,*result)
    assert [s for s in text.splitlines() if s.startswith('| ') and not s.startswith('| Format ')]==table


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify(Path(__file__).with_name('Roughness.md').read_text())
