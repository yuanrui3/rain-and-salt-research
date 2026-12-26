"""Fixed-site defrost losses. Importing this module never loads histories."""
from fractions import Fraction as Q
from pathlib import Path
import numpy as np
import origins
from measure import project
from registered import from_keys,take
from storage import factor,CLEAR
from response_study import close,independent_layout,match_arms,verify_inputs,TILES
from response_loss import measure,expanded,verify
from alignment_interval import EPS

HERE = Path(__file__).resolve().parent
GRID = tuple((x,y) for y in range(4) for x in range(4))
NAMES = ('full','offset','uncompressed')
WEIGHTS = (Q(0),Q(3,10),Q(1,2),Q(1))


def maps(keys):
    assert keys.shape==(16,128,128,3) and np.isfinite(keys).all()
    assert GRID==origins.OFFSETS
    def compare(images):
        main = np.stack([origins.gathered(a)[0] for a in images],axis=1)
        alt = np.stack([origins.rolled(a)[0] for a in images],axis=1)
        assert main.shape==alt.shape==(16,len(images),64,3)
        close(main,alt)
        return main,alt
    full = compare(keys)
    basis,w = factor(keys,'offset')
    assert w.dtype==np.dtype('<f2') and w.shape==(16,3)
    coeff = w.astype(float)
    a,b = compare(basis)
    primary = np.einsum('nk,jksd->jnsd',coeff,a)+CLEAR
    other = np.stack([(coeff @ x.reshape(3,-1)).reshape(16,64,3)+CLEAR for x in b])
    close(primary,other)
    raw = take(keys)
    direct = keys[:,8::16,8::16,:].reshape(16,64,3)
    np.testing.assert_array_equal(raw,direct)
    for j in range(16):
        yield ((full[0][j],full[1][j]),(primary[j],other[j]),(raw,direct))


def alternative(keys,frost):
    # Independently interpolate on the integer key grid and project to the hemisphere.
    u = 15*frost.reshape(-1)
    lo = np.floor(u).astype(int)
    hi = np.minimum(lo+1,15)
    xyz = keys[lo]+(u-lo)[:,None,None]*(keys[hi]-keys[lo])
    x,y,r = xyz.transpose(2,0,1)
    squared = x*x+y*y
    z = np.sqrt(np.maximum(0,1-squared))
    unit = np.stack((x,y,z),axis=-1)/np.hypot(np.hypot(x,y),z)[...,None]
    return unit,(int(np.count_nonzero(squared>1)),int(np.count_nonzero((r<0)|(r>1))))


def tile(keys,frost,target,reference):
    nights = len(frost)
    assert frost.shape==(nights,2,2) and nights>0
    assert target.shape==reference.shape==(4*nights,64,3)
    close(target,reference)
    close(np.linalg.norm(target,axis=-1),np.ones(target.shape[:2]))
    def arms(a):
        return a.reshape(nights,4,64,3).transpose(0,2,1,3)
    t = arms(target)
    t2 = independent_layout(reference,nights,64)
    uncompressed = None
    for origin,bank in zip(GRID,maps(keys),strict=True):
        pairs,repairs = [],[]
        for name,(first,second) in zip(NAMES,bank,strict=True):
            pred,_,disk,clamp = project(from_keys(first,frost))
            other,counts = alternative(second,frost)
            assert counts==(disk,clamp)
            close(pred,other)
            if name=='uncompressed':
                if uncompressed is None:
                    uncompressed = pred.copy()
                np.testing.assert_array_equal(pred,uncompressed)
            x = measure(arms(pred),t)
            y = expanded(independent_layout(other,nights,64),t2)
            verify(x,y)
            pairs.append((x,y))
            repairs.extend(counts)
        yield origin,np.array(pairs),tuple(repairs)


def exact(x):
    return Q(format(float(x),'.17e'))


def vote(row,p):
    r,c = row
    d = p*r+(1-p)*c
    return int(d>EPS)-int(d< -EPS)


def compare_paths(values):
    assert values.shape==(3,2,6)
    for a,b in values:
        verify(a,b)
    delta = values[1]-values[0]
    close(*delta)
    x,y = (tuple(map(exact,z[2:4])) for z in delta)
    assert all(vote(x,p)==vote(y,p) for p in WEIGHTS)
    return delta[0]


def archived(corner,baseline):
    old,control = {},{}
    for line in corner.splitlines():
        row = line.split()
        if row[:2]==['2','normal'] and row[2].isdigit() and row[3] in NAMES[:2]:
            k = int(row[2]),row[3]
            assert k not in old
            old[k] = np.array(list(map(float,row[4:])))
            assert old[k].shape==(6,)
    for line in baseline.splitlines():
        row = line.split()
        if row and row[0]=='sites' and row[1]!='all' and row[3].isdigit():
            u,v,phase = map(int,row[1:4])
            k = (u,v),phase
            assert k not in control
            control[k] = np.array(list(map(float,row[4:6])))
    assert set(old)=={(t,n) for t in TILES for n in NAMES[:2]}
    assert set(control)=={(o,t) for o in GRID for t in TILES}
    return old,control


def audit(stream,old,control):
    data = {}
    for phase,origin,values,counts in stream:
        key = origin,phase
        assert key in control and key not in data
        assert len(counts)==6 and all(type(n)==int and 0<=n<=512*4*64 for n in counts)
        compare_paths(values)
        for method in range(2):
            for path in range(2):
                if origin==(0,0):
                    close(values[method,path],old[phase,NAMES[method]])
        for path in range(2):
            close(values[1,path,:2]-values[0,path,:2],control[key])
        data[key] = values,counts
    assert set(data)=={(o,t) for o in GRID for t in TILES}
    grid = {}
    for o in GRID:
        avg = np.mean([data[o,t][0] for t in TILES],axis=0)
        grid[o] = compare_paths(avg)
    compare_paths(np.mean([data[o,t][0] for o in GRID for t in TILES],axis=0))
    return data,grid


def collect():
    import replay
    assert tuple(replay.PHASES)==TILES
    f = replay.contrast.inputs()[2]
    verify_inputs(f,replay.contrast.interaction)
    with (HERE.parent/'finer.jsonl').open() as lines:
        match_arms(lines,f)
    old,control = archived((HERE/'response.txt').read_text(),(HERE/'offsets.txt').read_text())
    def stream():
        for phase in TILES:
            keys = replay.reference(phase)[::2][...,[0,1,3]]
            close(take(keys),replay.second_target(np.arange(16)/15,phase)[...,[0,1,3]])
            target = replay.target(f,phase)[...,:3]
            ref = replay.second_target(f,phase)[...,:3]
            for o,v,c in tile(keys,f,target,ref):
                yield phase,o,v,c
    data,grid = audit(stream(),old,control)
    totals = np.sum([counts for _,counts in data.values()],axis=0).reshape(3,2).sum(0)
    repair_row, = [s for s in (HERE/'offsets.txt').read_text().splitlines() if s.startswith('repairs sites ')]
    assert list(totals)==list(map(int,repair_row.split()[2:]))
    return data,grid
