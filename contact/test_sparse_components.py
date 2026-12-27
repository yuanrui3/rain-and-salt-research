"""Test every candidate at costs 8 through 10 by parallel set intersection."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations,product
from pathlib import Path
import numpy as np
from test_phase_channels import reconstruct,membership
import sparse_components as sc


def check():
    with redirect_stdout(StringIO()):
        data = reconstruct()
    _,valid,joint = membership(data,[0,1,2,3])
    panels = [s for s in combinations(range(16),8) if sum(2**i for i in s) in valid]
    assert len(panels)==144 and joint<=valid
    src,c = sc.prepare()
    answers = sc.search(src,c)
    assert list(map(len,answers))==[3,3]
    designs = []
    for s in panels:
        for n in range(3):
            designs.extend((s,p) for p in combinations(product(s,'xyz'),n))
        designs.extend((s,tuple(product(pair,'xyz'))) for pair in combinations(s,2))
    assert len(designs)==144*(301+28)
    def plane(flags):
        return int.from_bytes(np.packbits(flags,bitorder='little'),'little')
    selected = [[plane([(i,ch) in p for s,p in designs]) for ch in 'xyz']+
                [plane([i in s for s,p in designs])] for i in range(16)]
    values = {(seed,d):{z:q[19+d+z]-q[18+d+z] for z in range(-2,3)}
              for seed,q in data.items() for d in range(-16,17)}
    paths = ((0,-1,-2),(0,-1,0,1),(0,1,2))
    kept = [(1<<len(designs))-1]*2
    for a,b in combinations(values,2):
        ok = {}
        for z in range(-2,3):
            first = second = 0
            diff = values[a][z]!=values[b][z]
            for i in np.flatnonzero(diff.any(axis=1)):
                applicable = 0
                for j in np.flatnonzero(diff[i]):
                    applicable |= selected[i][j]
                second |= first & applicable
                first |= applicable
            ok[z] = second
        for path in paths:
            strong = 0
            for z in path:
                strong |= ok[z]
            if a[1]!=b[1]:
                kept[0] &= strong
            kept[1] &= strong
    sites = (0,1,2,3,4,5,13,15)
    extra = ((0,'x'),(4,'y'))
    article = Path(__file__).with_name('SparseComponents.md').read_text().splitlines()
    for k,bits in enumerate(kept):
        flags = np.unpackbits(np.frombuffer(bits.to_bytes(len(designs)//8,'little'),dtype=np.uint8),
                              bitorder='little')
        passed = {p for p,flag in zip(designs,flags,strict=True) if flag}
        assert sum(len(p)==6 for s,p in passed)==(3,2)[k]
        for n in range(3):
            good = {(s,p) for s,p in passed if len(p)==n}
            assert answers[k][n]==good==({(sites,extra)} if n==2 else set())
            label = ('shift','joint')[k]
            assert article.count(f'| {label} | {n} | {len(good)} | {len({s for s,p in good})} |')==1

    # Direct projection on the first walk, retaining only the extra y at 4.
    collisions = {}
    for z in paths[0]:
        missing = {}
        for drop in sites:
            seen = {}
            for key,v in values.items():
                signature = tuple(v[z][i,3] for i in sites if i!=drop)
                if drop!=4:
                    signature += (v[z][4,1],)
                for other in seen.get(signature,[]):
                    missing.setdefault((other,key),drop)
                seen.setdefault(signature,[]).append(key)
        collisions[z] = missing
    pair = min(set.intersection(*(set(m) for m in collisions.values())))
    assert pair==((102,-15),(102,15))
    drops = tuple(collisions[z][pair] for z in paths[0])
    assert drops==(15,0,4)
    diff = values[pair[0]][0]!=values[pair[1]][0]
    assert diff[0,0] and diff[15,3]
    for k in range(2):
        assert sc.witness(src,c,k,sites,extra)==(*pair,paths[0],drops,((0,(0,15)),))
    sc.report(src,c,answers)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
