"""Check clipped byte boxes, integer witnesses and every centre selection."""
from pathlib import Path
import numpy as np
from patch_noise import analyze,separation
from patch_read import P,N,MODES,CHANNELS,load_model
from test_patch_read import verify_material,winners


def oracle(t,sl,h,e):
    blocks = [t[:,:,sl]]
    if h:
        blocks += [np.vstack((blocks[0][:1],blocks[0][:-1])),
                   np.vstack((blocks[0][1:],blocks[0][-1:]))]
    rows = np.concatenate(blocks,axis=-1)
    low,high = np.maximum(rows-e,0),np.minimum(rows+e,255)
    i,j = np.triu_indices(N,1)
    lo = np.maximum(low[i],low[j])
    hi = np.minimum(high[i],high[j])
    compatible = np.all(lo<=hi,axis=-1)
    np.testing.assert_array_equal(compatible,separation(t,sl,h)<=2*e)
    full = compatible.all(axis=1)
    witness = lo[full]
    assert witness.dtype.kind=='i' and np.all((0<=witness)&(witness<=255))
    for a in (i,j):
        assert (np.abs(rows[a[full]]-witness)<=e).all()
    mask = compatible @ (1<<np.arange(P))
    hist = np.bincount(mask,minlength=1<<P)
    gaps = np.zeros_like(hist)
    np.maximum.at(gaps,mask,j-i)
    for b in range(P):
        u = hist.reshape(-1,2,1<<b)
        u[:,0] += u[:,1]
        v = gaps.reshape(-1,2,1<<b)
        v[:,0] = np.maximum(v[:,0],v[:,1])
    assert hist[0]==N*(N-1)//2 and gaps[0]==N-1
    return hist,gaps


def check():
    model = load_model()
    tables = [verify_material(m,model)[0] for m in MODES]
    lines = Path(__file__).with_name('patch-read.txt').read_text().splitlines()
    for name,sl in CHANNELS.items():
        for h in (0,1):
            start = lines.index(f'{name} {h}')
            for e,opts,best,metrics in analyze(tables,sl,h):
                stats = np.array([oracle(t,sl,h,e) for t in tables])
                total = stats[:,0].sum(axis=0)
                assert winners(total-total[-1])==opts
                assert min((stats[:,1,1<<i].max(),i) for i in range(P))==best
                if not e:
                    base = stats
                    clean = sum(1<<i for i in opts[0])
                    assert lines[start+3].split()[1:]==[str(len(opts[0])),str(len(opts)),','.join(map(str,opts[0]))]
                    for j in range(2):
                        assert int(lines[start+j+1].split()[5])==stats[j,0,-1]
                else:
                    assert (stats>=base).all()
                for a,(full,fixed) in zip(stats,metrics,strict=True):
                    assert tuple(a[:,-1])==full and tuple(a[:,clean])==fixed


if __name__=='__main__':
    check()
