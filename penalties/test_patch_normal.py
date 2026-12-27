"""Scalar wave replay and an unclipped difference criterion."""
from math import tau,sin,cos,tanh,floor
import numpy as np
from patch_transfer import freeze,target,matches,patterns,UV,MODES,P,N,load_model
from math import hypot
from patch_normal import fixture,family,trajectory,forecast,cover,material
from test_patch_return import path,smooth


def scalar(model,mode,p):
    phases = np.random.default_rng(p).random(4)*tau
    z = np.empty((N,P,3))
    for i,(u,v) in enumerate(UV):
        angles = [tau*(a*u+b*v)+t for (a,b),t in zip(((3.1,1.7),(-1.9,5.7),(7.9,-2.3),(6.4,8.2)),phases)]
        c = list(map(cos,angles))
        s = list(map(sin,angles))
        for x in range(N):
            f = x/255
            if mode=='neural':
                h = s+c+[2*f-1]
                for j in '123':
                    h = [float(b)+sum(float(w)*v for w,v in zip(col,h)) for col,b in zip(model['w'+j].T,model['b'+j])]
                    if j!='3':
                        h = list(map(tanh,h))
                dx,dy,d = h
            else:
                height = .44*c[0]-.32*c[1]+.18*c[2]+.26*c[3]
                ridge = tanh(3.2*height+1.8*f-.9)
                d = .68*ridge+.22*c[2]*s[0]
                vectors = ((3.1,1.7),(-1.9,5.7),(7.9,-2.3),(6.4,8.2))
                dx,dy = [(.65+.73*(1-ridge**2))*sum(a*b*w[k]/hypot(*w)
                         for a,b,w in zip(s,(.44,-.32,.18,.26),vectors)) for k in (0,1)]
            z[x,i] = [f*min(1.5,max(-1.5,v)) for v in (dx,dy,d)]
    return z



def check(q,e,model,bases):
    grid = family(q)
    rows,y = trajectory(q,e,grid,model)
    raw,g = forecast(q,e,grid)
    paths = [list(path((q[0],r),e,0)) for r in (grid[0],grid[-1])]
    w = (grid-grid[0])/(grid[-1]-grid[0]) if len(grid)>1 else grid*0
    for i,((h,a),(_,b)) in enumerate(zip(*paths)):
        assert abs(g[i]-smooth((floor(255*smooth(-h/1.25)+.5)/255-.04)/.90))<1e-12
        np.testing.assert_array_equal(raw[:,i],np.floor(.5+216.75*smooth(-h/1.6)*(a+w*(b-a))))
    idx = np.empty((2,len(rows)),int)
    for t in range(2):
        for start,mid,end in cover(y,t):
            idx[t,start:end+1] = mid
    codes = raw[rows]
    changes = False
    labels = []
    result = np.zeros((2,2,2))
    for m,mode in enumerate(MODES):
        measured = material(mode,g,model)
        for i,c in enumerate(codes.T):
            vals,inv = np.unique(c,return_inverse=True)
            inv = inv.reshape(-1)
            v = bases[m][vals]*g[i]
            n = np.ones_like(v)
            n[:,:,:2] = v[:,:,:2]*.14
            n /= np.linalg.norm(n,axis=-1,keepdims=True)
            np.testing.assert_allclose(n,measured[i,vals,:,:3],atol=1e-12,rtol=0)
            if len(vals)==1:
                continue
            z = np.floor(128+127.5*n).astype(int)
            delta = np.diff(z,axis=0)
            changes |= bool(((delta>0).any(axis=0)&(delta<0).any(axis=0)).any())
            if delta.any():
                label = list(map(lambda a:a.astype(np.uint8).tobytes(),z))
                lookup = dict(zip(label,range(len(label))))
                labels.append(np.array([lookup[s] for s in label],dtype=np.uint8)[inv])
            for t in range(2):
                a,b = np.nonzero(np.bincount(inv*N+inv[idx[t]],minlength=N*N).reshape(N,N))
                r,s = n[a],n[b]
                angle = np.degrees(np.arctan2(np.linalg.norm(np.cross(r,s),axis=-1),(r*s).sum(axis=-1)))
                result[t,m] = np.maximum(result[t,m],[abs(z[a]-z[b]).max(),angle.max()])
    normal = np.stack(labels,axis=1) if labels else np.zeros((len(rows),1))
    keys = list(map(bytes,normal))
    rough = np.cumsum(np.r_[0,np.diff(y,axis=0).any(axis=1)])
    return (len(set(rough)),len(set(keys)),len(set(zip(rough,keys)))),changes,result


if __name__=='__main__':
    from pathlib import Path
    model = load_model()
    z,_,events = fixture(model)
    bases = [scalar(model,m,100) for m in MODES]
    data = [check(q,e,model,bases) for q,e in zip(z,events['cold'])]
    rows = [s.split() for s in Path(__file__).with_name('patch-normal.txt').read_text().splitlines()]
    numbers,flags,stats = zip(*data)
    for row,col in zip(rows[:3],zip(*numbers)):
        assert list(map(float,row[1:]))==[min(col),np.median(col),max(col),(max(col)-1).bit_length()]
    assert int(rows[3][-1])==sum(flags)
    assert int(rows[3][1])==sum(j>r for r,n,j in numbers)
    assert int(rows[3][2])==sum((j-1).bit_length()>(r-1).bit_length() for r,n,j in numbers)
    for t,m,count,d,angle,positive in rows[4:]:
        x,a = np.array(stats)[:,int(t),MODES.index(m)].T
        assert sum(x>0)==int(count) and max(x)==int(d)
        assert abs(max(a)-float(angle))<1e-9 and sum(a>1e-8)==int(positive)
