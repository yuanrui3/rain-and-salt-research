"""Conditional bit budget for both materials on an ordered rime family."""
import numpy as np
from patch_witness import fixture,load_model,MODES,N,P,UV,evaluate,study,states
from cell import rates

TOL = (0,1,2,4,8,16)


def family(state):
    h,r = state
    if h>=0:
        return np.array([r])
    grid = np.arange(65536)/65535.
    q = np.column_stack((np.full(len(grid),h),grid))
    return np.unique(np.append(grid[(study.SURFACE.packed(q)==study.SURFACE.packed(state)).all(axis=1)],r))


def trajectory(state,event,grid,model):
    z = states(state[None],event[None],0)[:,0]
    packed = study.SURFACE.packed(z)
    u = np.clip((packed[:,0]/255-.04)/.90,0,1)
    gate = u*u*(3-2*u)
    depth = np.clip(-z[:,0]/1.6,0,1)
    if state[0]>=0:
        codes = packed[None,:,2]
    else:
        assert (z[:,0]<0).all()
        _,_,target,rate = rates(event[None])
        factor = -np.expm1(-rate*np.arange(1,185)/60)
        r = grid[:,None]+(target-grid[:,None])*factor
        codes = np.floor(.5+255*(.85*r*(depth*depth*(3-2*depth)))).astype(np.uint8)
    np.testing.assert_array_equal(codes[np.searchsorted(grid,state[1])],packed[:,2])
    rows = np.r_[0,1+np.flatnonzero((codes[1:]!=codes[:-1]).any(axis=1))]
    fields = []
    for mode in MODES:
        raw = evaluate(np.tile(UV,(N,1)),np.repeat(np.arange(N)/255,P),100,1,model,mode)[:,3].reshape(N,P)
        table = np.floor(255*(.09+gate[:,None,None]*(raw[None]-.09))+.5).astype(np.uint8)
        fields.append(table[np.arange(184),codes[rows]])
    values = np.concatenate(fields,axis=2).reshape(len(rows),-1)
    assert (values[1:]>=values[:-1]).all()
    return rows,values


def solve(grid,rows,y):
    uniform = []
    for b in range(17):
        v = np.minimum((grid*(1<<b)).astype(int),(1<<b)-1)
        cuts = np.r_[0,1+np.flatnonzero(v[1:]!=v[:-1]),len(v)]
        a = np.searchsorted(rows,cuts[:-1],side='right')-1
        f = np.searchsorted(rows,cuts[1:]-1,side='right')-1
        keep = a!=f
        uniform.append(int((y[f[keep]]-y[a[keep]]).max(initial=0)))
    for t in TOL:
        i = 0
        starts = []
        while i<len(rows):
            starts.append(i)
            lo,hi = i,len(rows)
            while hi-lo>1:
                j = (lo+hi)//2
                if (y[j]-y[i]).max()<=2*t:
                    lo = j
                else:
                    hi = j
            assert (y[lo]-y[i]).max()<=2*t
            assert hi==len(rows) or (y[hi]-y[i]).max()>2*t
            i = hi
        yield len(starts),next((b for b,d in enumerate(uniform) if d<=2*t),17)


def main():
    model = load_model()
    z,_,events = fixture(model)
    records = []
    for q,e in zip(z,events['cold']):
        grid = family(q)
        records.append(list(solve(grid,*trajectory(q,e,grid,model))))
    for t,a in zip(TOL,np.array(records).transpose(1,2,0)):
        size,b = a
        bits = np.array([(int(x)-1).bit_length() for x in size])
        good = b[b<17]
        print(t,min(size),np.median(size),max(size),max(bits),np.median(good),max(good),
              sum(b==17),sum((bits<b)&(b<17)),flush=True)


if __name__=='__main__':
    main()
