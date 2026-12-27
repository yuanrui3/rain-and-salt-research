"""Reconstruct shader outputs and test all panels in parallel by bit planes."""
from decimal import Decimal,ROUND_HALF_UP,localcontext
from functools import lru_cache
from itertools import combinations,product
from math import cos,sin,tau
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
import phase_channels as pc


def field(seed,model):
    phase = np.random.default_rng(seed).random(4)*tau
    waves = [(3.1,1.7),(-1.9,5.7),(7.9,-2.3),(6.4,8.2)]
    values = []
    f = np.arange(109,147)/255
    for i,j in product(range(1,8,2),repeat=2):
        angles = [p+tau*(a*i+b*j)/8 for p,(a,b) in zip(phase,waves)]
        x = np.array([[sin(a) for a in angles]+[cos(a) for a in angles]+[2*v-1] for v in f])
        for k in '123':
            x = np.einsum('ij,jk->ik',x,model['w'+k])+model['b'+k]
            if k!='3':
                x = np.tanh(x)
        u,v,r = np.clip(x,-1.5,1.5).T
        nx,ny = .14*f*u,.14*f*v
        inv = 1/np.hypot(1,np.hypot(nx,ny))
        values.append(np.stack((nx*inv,ny*inv,inv,np.clip(.09+f*(.42+.16*r),.04,1)),1))
    return np.stack(values,1)


def quantize(x):
    with localcontext() as ctx:
        ctx.prec = 1100
        out = np.empty(x.shape,dtype=int)
        for index,v in np.ndenumerate(x):
            y = Decimal.from_float(float(v))
            normal = index[-1]<3
            assert (-1 if normal else 0)<=y<=1
            unit = Decimal(2 if normal else 1)/255
            scaled = (y+int(normal))*255/(2 if normal else 1)
            nearest = scaled.to_integral_value(rounding=ROUND_HALF_UP)
            assert (Decimal('.5')-abs(nearest-scaled))*unit>Decimal('1e-12')
            out[index] = int(nearest)
        return out


def reconstruct():
    data = {}
    with np.load(pc.hp.ROOT/'materials/calibration.npz',allow_pickle=False) as m:
        for seed,x,q in pc.tables():
            ref = field(seed,m)
            assert np.isfinite(ref).all() and np.max(abs(ref-x.reshape(ref.shape)))<=1e-12
            assert np.array_equal(quantize(x),q.reshape(x.shape))
            data[seed] = quantize(ref)
            assert np.array_equal(data[seed],q)
    assert sorted(data)==list(range(100,104))
    return data


def membership(data,channels):
    # Each integer encodes the panels selecting the corresponding site.
    planes = []
    for j in range(16):
        bits = (np.arange(65536)>>j)&1
        planes.append(int.from_bytes(np.packbits(bits,bitorder='little'),'little'))

    @lru_cache(None)
    def robust(difference):
        one = two = 0
        for j in difference:
            two |= one & planes[j]
            one |= planes[j]
        return two

    values = {}
    for seed,q in data.items():
        for shift in range(-16,17):
            values[seed,shift] = {z:(q[19+shift+z]-q[18+shift+z])[:,channels]
                                  for z in range(-2,3)}
    common = [(1<<65536)-1]*3
    paths = ((0,-1,-2),(0,-1,0,1),(0,1,2))
    first = [None]*3
    for a,b in combinations(values,2):
        diffs = {z:tuple(np.flatnonzero(np.any(values[a][z]!=values[b][z],axis=1)).tolist())
                 for z in range(-2,3)}
        ok = {z:robust(diff) for z,diff in diffs.items()}
        relevant = (a[0]==b[0],a[1]!=b[1],True)
        for route in paths:
            passes = 0
            for z in route:
                passes |= ok[z]
            for k,required in enumerate(relevant):
                if required:
                    common[k] &= passes
                    if not passes:
                        drops = tuple(min(diffs[z],default=0) for z in route)
                        candidate = (min(route),a,b,route,drops)
                        if first[k] is None or candidate<first[k]:
                            first[k] = candidate
    if channels==[0,1,2]:
        assert first==[(-2,(100,-16),(100,-5),paths[0],(13,10,12))]*3
        for _,a,b,route,drops in first:
            for z,drop in zip(route,drops,strict=True):
                for i in range(16):
                    if i!=drop:
                        assert np.array_equal(values[a][z][i],values[b][z][i])
    for bits in common:
        flags = np.unpackbits(np.frombuffer(bits.to_bytes(8192,'little'),dtype=np.uint8),bitorder='little')
        yield set(map(int,np.flatnonzero(flags)))
    robust.cache_clear()


def check():
    with redirect_stdout(StringIO()):
        data = reconstruct()
    results = pc.run()
    lines = Path(__file__).with_name('PhaseChannels.md').read_text().splitlines()
    for label,channels,rows in zip(('R','N','NR'),([3],[0,1,2],[0,1,2,3]),results,strict=True):
        assert list(membership(data,channels))==rows
        for task,valid in zip(('known','shift','joint'),rows,strict=True):
            if valid:
                n = min(m.bit_count() for m in valid)
                panels = [tuple(i for i in range(16) if (m>>i)&1) for m in valid if m.bit_count()==n]
                first = ' '.join(map(str,min(panels)))
                row = f'{n} | {len(panels)} | {n*len(channels)} | {first}'
            else:
                row = '— | 0 | — | —'
            assert lines.count(f'| {label} | {task} | {len(valid)} | {row} |')==1


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
