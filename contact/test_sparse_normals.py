"""Rebuild the material and propagate possible designs as bit sets."""
from itertools import combinations,product
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
from test_phase_channels import reconstruct,membership
import sparse_normals as sn


def audit():
    with redirect_stdout(StringIO()):
        data = reconstruct()
    _,shift,joint = membership(data,[0,1,2,3])
    panels = [s for s in combinations(range(16),8) if sum(2**i for i in s) in shift]
    assert len(panels)==144
    assert min(m.bit_count() for m in shift)==8 and joint<=shift
    source = sn.inputs()
    answers = sn.solve(source)
    assert set(panels)==set(answers)
    designs = [(s,tuple(i for i,keep in zip(s,bits) if keep)) for s in panels
               for bits in product((0,1),repeat=8)]
    planes = []
    for j in range(16):
        planes.append([int.from_bytes(np.packbits([j in d[k] for d in designs],bitorder='little'),'little')
                       for k in (0,1)])
    values = {(seed,d):{z:q[19+d+z]-q[18+d+z] for z in range(-2,3)}
              for seed,q in data.items() for d in range(-16,17)}
    accepted = [(1<<len(designs))-1]*2
    routes = ((0,-1,-2),(0,-1,0,1),(0,1,2))
    optimum = (0,1,2,3,4,5,13,15)
    for a,b in combinations(values,2):
        passes = {}
        for z in range(-2,3):
            diff = values[a][z]!=values[b][z]
            one = two = 0
            for i in np.flatnonzero(diff.any(axis=1)):
                plane = planes[i][0 if diff[i,3] else 1]
                two |= one & plane
                one |= plane
            passes[z] = two
        for route in routes:
            good = 0
            for z in route:
                good |= passes[z]
            if a[1]!=b[1]:
                accepted[0] &= good
            accepted[1] &= good
    for k,bits in enumerate(accepted):
        flags = np.unpackbits(np.frombuffer(bits.to_bytes(len(designs)//8,'little'),dtype=np.uint8),
                              bitorder='little')
        winners = [p for p,flag in zip(designs,flags,strict=True) if flag]
        assert set(winners)=={(s,p) for s,row in answers.items() for p in row[k]}
        assert min(winners,key=lambda v:(len(v[1]),v))==(optimum,(0,4))
        lines = Path(__file__).with_name('SparseNormals.md').read_text().splitlines()
        for n in range(9):
            sites = [s for s,p in winners if len(p)==n]
            label = ('shift','joint')[k]
            assert lines.count(f'| {label} | {n} | {len(sites)} | {len(set(sites))} |')==1
    # Directly project all deletions for the first route after losing the triple at 0.
    ambiguous = {}
    for z in routes[0]:
        missing = {}
        for drop in optimum:
            seen = {}
            for key,v in values.items():
                signature = tuple(tuple(v[z][i]) if i==4 else int(v[z][i,3])
                                  for i in optimum if i!=drop)
                for other in seen.get(signature,[]):
                    missing.setdefault((other,key),drop)
                seen.setdefault(signature,[]).append(key)
        ambiguous[z] = missing
    pair = min(set.intersection(*(set(m) for m in ambiguous.values())))
    assert pair==((102,-15),(102,15))
    assert tuple(ambiguous[z][pair] for z in routes[0])==(15,0,4)
    diff = values[pair[0]][0]!=values[pair[1]][0]
    assert diff[0,:3].any() and diff[15,3]
    for k in (0,1):
        assert sn.witness(source,optimum,(0,4),k)==(*pair,routes[0],(15,0,4),(0,))
    sn.report(source,answers)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit()
