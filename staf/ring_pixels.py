"""Minimum raw coordinate selection across the inspected training identities."""
from itertools import combinations,product
from math import comb
from pathlib import Path
import runpy

from ring_ranks import compact,smallest,lower
from ring_phase import build
from ring_matching import realize
from ring_unlabelled import summarize,compatible,certify


def design(raw,columns,kind,width):
    distinct = compact(raw)
    assert distinct and all(distinct)
    selected = smallest(distinct)
    k = len(selected)
    assert all(r.intersection(selected) for r in raw)
    # Direct enumeration over all positions, retaining even dominated columns.
    # Each bit marks a pair excluded by this single position.
    proof = None
    if sum(comb(columns,j) for j in range(k+1))>1000000:
        proof = lower(distinct,k)
        if not proof.startswith('disjoint '):
            print(kind,k,width*k,'count pending',*selected)
            print(proof)
            return selected
        blocks = [tuple(map(int,part.split(','))) for part in proof.split()[1:]]
        assert len(blocks)==k and all(set(block) in raw for block in blocks)
        assert len(set().union(*blocks))==sum(map(len,blocks))
    masks = [0]*columns
    for i,r in enumerate(raw):
        for x in r:
            masks[x] |= 1<<i
    full = (1<<len(raw))-1
    winners = []
    for j in ([k] if proof else range(k+1)):
        candidates = product(*blocks) if proof else combinations(range(columns),j)
        for z in candidates:
            excluded = 0
            for x in z:
                excluded |= masks[x]
            if excluded==full:
                assert j==k
                winners.append(tuple(sorted(z)))
    assert min(winners)==selected and len(set(winners))==len(winners)
    if proof:
        print(proof)
    print(kind,k,width*k,'optima',len(winners),'first',*selected)
    return selected


def run(n,data):
    X,Y = [[summarize(surface[h,t],'registered',n) for surface in data for t in range(6)]
           for h in range(2)]
    raw = [{i for i,(((a,b),_),((c,d),_)) in enumerate(zip(x,y,strict=True))
            if max(a,c)>min(b,d)} for x,y in product(X,Y)]
    assert len(raw)==9216 and all(raw)
    print('lamps',n)
    chosen = design(raw,16*n,'positions',1)
    sites = design([{i//n for i in r} for r in raw],16,'sites',n)
    lamps = design([{i%n for i in r} for r in raw],n,'lamps',16)
    assert len(chosen)<=min(len(sites)*n,len(lamps)*16)
    for h,bank in enumerate((X,Y)):
        for idx,panel in enumerate(bank):
            for p in chosen:
                site,lamp = divmod(p,n)
                brightness = float(data[idx//6][h,idx%6,site,lamp])
                (a,b),(lo,hi) = panel[p]
                assert lo*100/99==brightness==hi*100/101
                for code in range(a,b+1):
                    realize(code,(lo,hi))
    def read(v,ids):
        return [v[i] for i in ids]
    assert not any(compatible(read(x,chosen),read(y,chosen)) for x,y in product(X,Y))
    for p in chosen:
        remaining = tuple(i for i in chosen if i!=p)
        pair = next(k for k,r in enumerate(raw) if r.intersection(chosen)=={p})
        i,j = divmod(pair,len(Y))
        x,y = read(X[i],remaining),read(Y[j],remaining)
        certify(x,y)
        assert compatible(x,y)
        print('drop',p,'site_lamp',*divmod(p,n),'AB_BA',*divmod(i,6),*divmod(j,6))
    return len(chosen)


def main():
    study = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))
    model = study['load_model']()
    rime = study['observations']()[:,0,:]
    data = [build(study,model,rime,i) for i in range(16)]
    first,second = [run(n,data) for n in (4,5)]
    assert first>=second


if __name__=='__main__':
    main()
