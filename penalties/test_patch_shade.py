"""Enumerate all aligned grid pairs and use independent angular checks."""
from pathlib import Path
from test_patch_normal import scalar,path,smooth
from test_patch_memory import codes
from patch_shade import MODES,PHASES,load_model,groups,pairs,errors,N,MAX,np


def enumerate_pairs(q,e):
    observed = pairs(q,e)
    h,r = q
    _,f,d = codes(q)
    all_grid = np.arange(MAX+1) if h<0 else np.array([0])
    grid = all_grid[np.trunc(.5+d*(all_grid/MAX))==f]
    a = list(path((h,0.),e,False))
    b = list(path((h,float(h<0)),e,False))
    gate = np.array([int(.5+255*smooth(-v/1.25)) for v,u in a])
    grid_values = np.r_[grid/MAX,r]
    raw = np.empty((len(grid_values),184),np.int32)
    for i,((depth,lo),(check,hi)) in enumerate(zip(a,b)):
        assert check==depth and hi>=lo
        raw[:,i] = np.floor(.5+216.75*smooth(-depth/1.6)*(lo+grid_values*(hi-lo)))
    for bits in (5,6):
        flags = np.arange(len(grid))*(1<<bits)//len(grid)
        _,left,size = np.unique(flags,return_index=True,return_counts=True)
        mid = np.repeat(left+(size-1)//2,size)
        closest = len(grid)-1-np.argmin(abs(grid[::-1]/MAX-r))
        word = raw*N+raw[np.r_[mid,mid[closest]]]+gate.astype(np.int32)*N*N
        for kind,x in ((0,word[:-1]),(1,word[-1])):
            np.testing.assert_array_equal(np.unique(x),observed[bits,kind])
    return observed


def check_table(keys,phases):
    cover,x = divmod(keys,N*N)
    a,b = divmod(x,N)
    out = np.zeros((len(keys),4))
    out[:,0] = abs(a-b)
    g = np.array([smooth((i/255-.04)/.9) for i in cover])[:,None]
    for basis in phases:
        def calculate(code):
            values = g[:,:,None]*basis[code]
            v = np.ones_like(values)
            v[:,:,:2] = .14*values[:,:,:2]
            v /= np.sqrt(np.sum(v*v,axis=2,keepdims=True))
            r = np.trunc(.5+255*(.09+.42*g*code[:,None]/255+.16*values[:,:,2]))
            return r,v,np.trunc(.5+127.5*(v+1))
        r,n,s = calculate(a)
        p,v,u = calculate(b)
        angle = np.degrees(np.arctan2(np.linalg.norm(np.cross(n,v),axis=2),(n*v).sum(axis=2)))
        out[:,1:] = np.maximum(out[:,1:],np.column_stack((abs(r-p).max(axis=1),
                                                        abs(s-u).max(axis=(1,2)),angle.max(axis=1))))
    return out


def check():
    model = load_model()
    phases = {m:[scalar(model,m,p) for p in PHASES] for m in MODES}
    archive = iter(Path(__file__).with_name('patch-shade.txt').read_text().splitlines())
    for name,z,events in groups(model):
        cases = [enumerate_pairs(q,e) for q,e in zip(z,events)]
        all_keys = sorted(set.union(*(set(x.tolist()) for row in cases for x in row.values())))
        keys = np.array(all_keys)
        for m in MODES:
            table = np.vstack([check_table(keys[i:i+2048],phases[m]) for i in range(0,len(keys),2048)])
            np.testing.assert_allclose(table,errors(keys,m,model),atol=1e-9,rtol=0)
            controls = np.array([N-1,(255*N+50)*N+50])
            assert not errors(controls,m,model)[:,1:].any()
            for bits in (5,6):
                for kind in (0,1):
                    violations = two = safe = 0
                    high = np.zeros(4)
                    for row in cases:
                        obs = table[np.searchsorted(keys,row[bits,kind])]
                        high = np.maximum(high,obs.max(axis=0))
                        violations += int(obs[:,1:3].max()>1)
                        large = obs[obs[:,0]==2]
                        if len(large):
                            two += 1
                            safe += int(large[:,1:3].max()<=1)
                    cells = next(archive).split()
                    assert cells[:4]==[name,m,str(bits),str(kind)]
                    np.testing.assert_allclose(list(map(float,cells[4:])),[*high,violations,two,safe],atol=1e-9,rtol=0)
    assert not list(archive)


if __name__=='__main__':
    check()
