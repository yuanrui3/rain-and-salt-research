"""Independent table reconstruction and parallel panel membership check."""
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import numpy as np
from test_transfer_panel import independent
import hidden_phase as hp


def audit():
    results = list(hp.study())
    sites,count,a,b,walk,drops,observed = hp.witness(results)
    planes = []
    for j in range(16):
        bits = (np.arange(65536)>>j)&1
        planes.append(int.from_bytes(np.packbits(bits,bitorder='little').tobytes(),'little'))

    @lru_cache(None)
    def robust(differ):
        # One bit per panel. A second selected difference defeats any one erasure.
        one = two = 0
        for j in differ:
            two |= one & planes[j]
            one |= planes[j]
        return two

    values = {}
    for seed in range(100,104):
        fields = independent(hp.ROOT,seed)
        assert np.min(abs((fields*255)%1-.5))>1e-12
        q = np.floor(fields*255+.5).astype(int)
        for d in range(-16,17):
            values[seed,d] = {z:q[:,128+d+z]-q[:,127+d+z] for z in range(-2,3)}
    all_sets = (1<<65536)-1
    common = [all_sets]*3
    paths = ((0,-1,-2),(0,-1,0,1),(0,1,2))
    for x,y in combinations(values,2):
        valid = {}
        for z in range(-2,3):
            unequal = tuple(np.flatnonzero(values[x][z]!=values[y][z]).tolist())
            valid[z] = robust(unequal)
        for route in paths:
            passes = 0
            for z in route:
                passes |= valid[z]
            if x[0]==y[0]:
                common[0] &= passes
            if x[1]!=y[1]:
                common[1] &= passes
            common[2] &= passes
    article = Path(__file__).with_name('HiddenPhase.md').read_text().splitlines()
    assert common[0]&common[1]==common[1] and common[1]&common[2]==common[2]
    for label,bits,(good,old,full) in zip(hp.TASKS,common,results,strict=True):
        flags = np.unpackbits(np.frombuffer(bits.to_bytes(8192,'little'),dtype=np.uint8),bitorder='little')
        assert set(np.flatnonzero(flags))==good
        assert old==full==(0,None)
        assert sum(1<<j for j in hp.FIRST) in good
        n = sum(w.bit_count()==9 for w in good)
        assert min(w.bit_count() for w in good)==9
        assert article.count(f'| {label} | {len(good)} | 9 | {n} | {n} |')==1
    lost = next(p for p in combinations(range(16),9)
                if (common[0]^common[1])>>sum(1<<j for j in p)&1)
    assert lost==sites==(0,1,2,3,4,6,7,8,9)
    pairs = set()
    first = None
    for route in paths:
        possible = {}
        for z in set(route):
            missing = {}
            for drop in sites:
                labels = {}
                retained = [i for i in sites if i!=drop]
                for key,v in values.items():
                    code = tuple(v[z][retained])
                    for other in labels.get(code,[]):
                        if other[1]!=key[1]:
                            missing.setdefault((other,key),drop)
                    labels.setdefault(code,[]).append(key)
            possible[z] = missing
        bad = set.intersection(*(set(v) for v in possible.values()))
        pairs.update(bad)
        if first is None and bad:
            pair = min(bad)
            first = (*pair,route,tuple(possible[z][pair] for z in route))
    assert len(pairs)==count==3
    assert first==(a,b,walk,drops)==((100,6),(101,13),(0,-1,-2),(0,0,0))
    for z,drop,row in zip(walk,drops,observed,strict=True):
        assert article.count(f'| {z} | {drop} | '+ ' '.join(map(str,row))+' |')==1
        for key in (a,b):
            assert tuple(values[key][z][[i for i in sites if i!=drop]])==row


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit()
