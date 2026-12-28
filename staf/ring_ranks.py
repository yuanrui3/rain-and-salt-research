"""Store selected quantiles of the synthetic linear codes at unit gain."""
from functools import lru_cache
from itertools import product,combinations
from pathlib import Path
import runpy
from ring_decode import make
from ring_phase import build


def compact(clauses):
    out = []
    for c in sorted(set(map(frozenset,clauses)),key=lambda a:(len(a),sorted(a))):
        if not any(r<=c for r in out):
            out.append(c)
    return tuple(out)


@lru_cache(None)
def smallest(rows):
    if not rows:
        return ()
    choices = []
    for x in sorted(rows[0]):
        left = tuple(r for r in rows if x not in r)
        choices.append(tuple(sorted((x,)+smallest(left))))
    return min(choices,key=lambda z:(len(z),z))


def lower(rows,k):
    # Disjoint clauses require distinct answers.
    def search(pool,need):
        if not need:
            return ()
        for i,r in enumerate(pool):
            if len(pool)-i<need:
                break
            result = search([s for s in pool[i+1:] if r.isdisjoint(s)],need-1)
            if result is not None:
                return (r,)+result
    proof = search(rows,k)
    if proof is not None:
        assert all(r.isdisjoint(s) for r,s in combinations(proof,2))
        assert len(proof)==k and set(proof)<=set(rows)
        return 'disjoint '+' '.join(','.join(map(str,sorted(r))) for r in proof)
    # Independent decision search using coverage bit masks.
    targets = {x:sum(1<<i for i,r in enumerate(rows) if x in r) for x in set.union(*map(set,rows))}
    def possible(mask,budget):
        if not mask:
            return True
        if not budget:
            return False
        i = mask.bit_length()-1
        return any(possible(mask&~t,budget-1) for t in targets.values() if t>>i&1)
    assert not possible((1<<len(rows))-1,k-1)
    return 'bitmask rejected '+str(k-1)


def finish(box,known):
    result = []
    v = 0
    for i,(a,b) in enumerate(box):
        v = known.get(i,max(v,a))
        assert a<=v<=b and (not result or result[-1]<=v)
        result.append(v)
    return result


def witness(X,Y,keep):
    known = {i:max(X[i][0],Y[i][0]) for i in keep}
    if any(v>min(X[i][1],Y[i][1]) for i,v in known.items()):
        return False
    a,b = finish(X,known),finish(Y,known)
    assert all(a[i]==b[i] for i in keep)
    return True


def tests():
    choices = [(a,b) for a in range(3) for b in range(a,3)]
    boxes = [t for t in product(choices,repeat=3) if all(list(v)==sorted(v) for v in zip(*t))]
    for mask in range(8):
        keep = [i for i in range(3) if mask>>i&1]
        possible = {t:{tuple(sorted(z)[i] for i in keep)
                       for z in product(*(range(a,b+1) for a,b in t))} for t in boxes}
        for t,u in product(boxes,repeat=2):
            assert bool(possible[t]&possible[u])==witness(t,u,keep)
    for mask in range(1,128):
        rows = compact([{i for i in range(3) if (j+1)>>i&1} for j in range(7) if mask>>j&1])
        optimum = min((z for k in range(4) for z in combinations(range(3),k)
                       if all(r.intersection(z) for r in rows)),key=lambda z:(len(z),z))
        assert smallest(rows)==optimum
        lower(rows,len(optimum))


def panel(row,n):
    _,box,original = make(row[:,:n])
    lamps = []
    for k in range(n):
        p = sorted(range(k,len(box),n),key=lambda j:original[j][0])
        sites = [box[j] for j in p]
        assert all(list(v)==sorted(v) for v in zip(*sites))
        lamps.append(sites)
    return lamps


def study(n,data):
    print('lamps',n)
    panels = [[panel(surface[h,k],n) for h,k in product(range(2),range(6))] for surface in data]
    pairs = [(s,p[i],p[6+j]) for s,p in enumerate(panels) for i,j in product(range(6),repeat=2)]
    raw = [{16*k+i for k in range(n) for i,(a,b) in enumerate(zip(X[k],Y[k]))
            if a[1]<b[0] or b[1]<a[0]} for s,X,Y in pairs]
    assert len(raw)==576 and all(raw)
    rows = compact(raw)
    chosen = smallest(rows)
    assert all(r.intersection(chosen) for r in raw)
    print('selected',len(chosen),'saved',16*n-len(chosen),'at',*[f'{i//16}:{i%16}' for i in chosen])
    print('certificate',lower(rows,len(chosen)))
    rank_rows = compact([{x%16 for x in r} for r in raw])
    masks = [sum(1<<i for i in r) for r in rank_rows]
    good = [m for m in range(1<<16) if all(m&z for z in masks)]
    size = min(m.bit_count() for m in good)
    opts = [tuple(i for i in range(16) if m>>i&1) for m in good if m.bit_count()==size]
    assert smallest(rank_rows)==min(opts)
    print('common',size,'bytes',size*n,'choices',len(opts),'first',*min(opts))
    lamps = [z for k in range(n+1) for z in combinations(range(n),k)
             if all(any(v//16 in z for v in r) for r in raw)]
    print('whole_lamps',len(lamps[0]),'first',*lamps[0])
    for key,keep in [('lower',(7,)),('center',(7,8)),('extreme',(0,15)),('common',min(opts)),('full',range(16))]:
        failures = []
        for (s,X,Y),r in zip(pairs,raw,strict=True):
            overlap = all(witness(x,y,keep) for x,y in zip(X,Y))
            assert overlap==(not any(v%16 in keep for v in r))
            if overlap:
                failures.append(s)
        print(key,'overlap',len(failures),len(set(failures)))
    return len(chosen),size


def main():
    tests()
    study_file = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))
    model = study_file['load_model']()
    rime = study_file['observations']()[:,0,:]
    data = [build(study_file,model,rime,i) for i in range(16)]
    first,second = [study(n,data) for n in (4,5)]
    assert all(y<=x for x,y in zip(first,second))


if __name__=='__main__':
    main()
