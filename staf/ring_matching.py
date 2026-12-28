"""Exact association checks on registered synthetic weather-order panels."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations, product
from pathlib import Path
import runpy

from ring_decode import make
from ring_phase import build


def match(edges):
    n = len(edges)
    right = {}
    def augment(i,seen):
        for j in edges[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in right or augment(right[j],seen):
                right[j] = i
                return True
        return False
    for i in range(n):
        augment(i,set())
    assert len(right)==len(set(right.values()))
    assert all(j in edges[i] for j,i in right.items())
    # From unmatched left vertices, follow unused edges to the right
    # and matched edges back to the left. Build and verify a dual cover.
    left = set(range(n))-set(right.values())
    while True:
        reach = {j for i in left for j in edges[i]}
        assert reach<=right.keys()
        new = left | {right[j] for j in reach}
        if left==new:
            break
        left = new
    cover = set(range(n))-left
    assert all(i in cover or j in reach for i,e in enumerate(edges) for j in e)
    assert len(cover)+len(reach)==len(right)
    return {i:j for j,i in right.items()}


def exact_small():
    for mask in range(512):
        edges = [[j for j in range(3) if mask>>(3*i+j)&1] for i in range(3)]
        assert len(match(edges))==max(sum(j in edges[i] for i,j in enumerate(p))
                                      for p in permutations(range(3)))
    assert len(match([[0,1],[0]]))==2
    assert len(match([[0],[0],[1,2]]))==2
    assert common((4,6),(6,8))
    X = [(0,0),(1,1),(1,1)]
    Y = [(0,1),(1,0),(1,1)]
    assert sorted(X)!=sorted(Y)
    assert all(sorted(a)==sorted(b) for a,b in zip(zip(*X),zip(*Y)))
    assert len(match([[j for j,y in enumerate(Y) if x==y] for x in X]))==1


def common(a,b):
    return max(a[0],b[0])<=min(a[1],b[1])


def realize(v,interval):
    a,b = interval
    x = max(a,F(2*v-1,510))
    assert 0<x<1 and a<=x<=b and 2*v-1<=510*x<2*v+1


def compare(x,y,n):
    _,A,U = x
    _,B,V = y
    def certify(i,j,k):
        p,q = n*i+k,n*j+k
        code = max(A[p][0],B[q][0])
        realize(code,U[p])
        realize(code,V[q])
    edges = [set(range(16)) for _ in range(16)]
    worst = 0
    for k in range(n):
        graph = [tuple(j for j in range(16) if common(A[n*i+k],B[n*j+k])) for i in range(16)]
        for i,e in enumerate(graph):
            edges[i].intersection_update(e)
        sol = match(graph)
        for i,j in sol.items():
            certify(i,j,k)
        worst = max(worst,16-len(sol))
        xs,ys = [sorted(range(16),key=lambda i:r[n*i+k][0]) for r in (U,V)]
        assert (len(sol)==16)==all(common(A[n*i+k],B[n*j+k]) for i,j in zip(xs,ys))
    fixed = {i for i,row in enumerate(edges) if i not in row}
    swap = any(fixed<={i,j} and i in edges[j] and j in edges[i] for i,j in combinations(range(16),2))
    chosen = match([sorted(row) for row in edges])
    for i,j in chosen.items():
        for k in range(n):
            certify(i,j,k)
    score = 16-len(chosen)
    assert len(fixed)>=score>=worst
    assert not swap or score==0
    assert fixed
    return len(fixed),score,worst,int(swap)


def study_rows():
    study = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))
    model = study['load_model']()
    rime = study['observations']()[:,0,:]
    data = [build(study,model,rime,s) for s in range(16)]
    for n in (4,5):
        rows = {}
        for s,surface in enumerate(data):
            panels = [[make(surface[h,t,:,:n]) for t in range(6)] for h in range(2)]
            for i,j in product(range(6),repeat=2):
                rows[s,i,j] = compare(panels[0][i],panels[1][j],n)
        if n==5:
            for key,r in rows.items():
                assert all(a>=b for a,b in zip(r[:3],prior[key][:3]))
                assert r[3]<=prior[key][3]
            print('increased',*[sum(r[k]>prior[key][k] for key,r in rows.items()) for k in range(3)])
        prior = rows
        yield n,rows


def main():
    exact_small()
    for n,rows in study_rows():
        print('lamps',n,'surface min_A min_B min_C first_weakest_B_AB BA')
        for s in range(16):
            local = [(r,i,j) for (t,i,j),r in rows.items() if t==s]
            d,i,j = min((r[1],i,j) for r,i,j in local)
            print('surface',s,min(r[0] for r,i,j in local),d,min(r[2] for r,i,j in local),i,j)
        for k,name in enumerate(('A','B','C','swap')):
            overlap = [key for key,r in rows.items() if r[k]==int(k==3)]
            print('overlap',name,len(overlap),len({s for s,i,j in overlap}),
                  'first',','.join(map(str,overlap[0])) if overlap else 'none')
            if k<3:
                hist = Counter(r[k] for r in rows.values())
                print('unmatched',name,*[f'{v}:{hist[v]}' for v in sorted(hist)])
                print('safe_one',name,16-len({s for (s,i,j),r in rows.items() if r[k]<=2}))


if __name__=='__main__':
    main()
