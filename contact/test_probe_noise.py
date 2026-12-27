"""Check every reported collision count by pairwise site comparisons."""
from pathlib import Path
import numpy as np
from shade_probe import fields


def main():
    rows = Path(__file__).with_name('probe-noise.txt').read_text().splitlines()[1:]
    results,witnesses,minima = {},{},{}
    for line in rows:
        tag,*v = line.split()
        if tag=='minimum':
            minima[tuple(v[:2])] = v[2:]
        elif tag=='witness':
            witnesses[tuple(v[:2])] = v[2:]
        else:
            b,name,r,a,n,c = v
            results[tag,int(b),name,int(r)] = int(a),int(n),int(c)
    assert (len(results),len(witnesses),len(minima))==(162,9,9)
    centers = np.arange(221)
    plus = np.column_stack([centers,centers-13,centers+13,
                            np.where(centers%13,centers-1,centers),
                            np.where(centers%13<12,centers+1,centers)])
    plus = np.where((plus<0)|(plus>=221),centers[:,None],plus)
    groups = {'known':centers[:,None],'near':plus,'global':centers[None,:]}
    i,j = np.triu_indices(17,1)
    for mode in ('base','reference','neural'):
        y = fields(mode)[1]
        first = {}
        for bits in range(4,13):
            codes = np.floor(y*((1<<bits)-1)+.5).astype(np.int32)
            for name,g in groups.items():
                a = codes[g]
                # Reduce over levels one pair at a time to bound temporary storage.
                gap = np.stack([np.min(abs(a[:,:,u,None]-a[:,None,:,v]),axis=(1,2))
                                for u,v in zip(i,j,strict=True)],axis=1)
                for r in (0,1):
                    failures = gap<=2*r
                    passed = (~failures.any(axis=1)).sum()
                    assert (passed,len(g),failures.sum())==results[mode,bits,name,r]
                    if passed==len(g):
                        first.setdefault((name,r),str(bits))
                if bits==8:
                    w = witnesses[mode,name]
                    if w==['none']:
                        assert gap.min()>2
                    else:
                        center,u,v,s,t,x,y0,z = map(int,w)
                        h,k = np.argwhere(gap<=2)[0]
                        assert (h,i[k],j[k])==(center,u,v)
                        assert s in g[h] and t in g[h]
                        assert (codes[s,u],codes[t,v])==(x,y0)
                        assert 0<=z<=255 and max(abs(z-x),abs(z-y0))<=1
        for name in groups:
            assert minima[mode,name]==[first.get((name,r),'-') for r in (0,1)]
    print('PASS 162 counts, nine minimum-width pairs and nine witness checks')


if __name__=='__main__':
    main()
