"""Equal-width comparison using shortest rotations at local midpoints."""
from pathlib import Path
import numpy as np
from frame_hold import PATH,rotation,step,observations,metrics,count,contrast
from tile_frame import basis,tiles
from pair_storage import unit


def carry(x,m,inverse):
    # Rodrigues rotation, with m on the upper hemisphere.
    k = np.stack((m[...,1],-m[...,0],np.zeros_like(m[...,0])),axis=-1)
    if inverse:
        k = -k
    v = np.cross(k,x)
    rotated = x+v+np.cross(k,v)/(1+m[...,2:])
    plus = m.copy()
    plus[...,2] += 1
    product = (x*m).sum(axis=-1,keepdims=True) if inverse else x[...,2:]
    result = x-plus*product/(1+m[...,2:])
    assert np.max(abs(result-rotated))<1e-12
    return result


def transport(x,headers):
    q = basis(headers/31)[:,None]
    a,b = np.moveaxis(tiles(x) @ q,1,0)
    m = unit(a+b)
    d = a-b
    v = carry(d,m,False)
    assert abs(v[...,2]).max()<1e-12
    v[...,2] = 0
    assert abs(carry(v,m,True)-d).max()<1e-12
    p = m[...,:2]/m[...,2:]
    if abs(p).max()>.125 or abs(v).max()>1/32:
        raise ValueError('transport overflow')
    rounded = np.rint(p*4088)/4088
    decoded = unit(np.concatenate((rounded,np.ones_like(m[...,2:])),axis=-1))
    def recover(direction,vec):
        half = carry(vec,direction,True)/2
        center = np.sqrt(1-(half**2).sum(axis=-1,keepdims=True))*direction
        return (np.stack((center+half,center-half),axis=1) @ q.transpose(0,1,3,2)).reshape(x.shape)
    assert abs(recover(m,v)-x).max()<1e-12
    return recover(decoded,np.rint(v*131040)/131040)


def trajectory(field,hold):
    previous = None
    headers,jumps,errors,measures = [],[],[],[]
    for angle in PATH:
        r = rotation(angle)
        x = field @ r.T
        h,ref = step(x,'slope_delta',previous,hold)
        headers.append(h)
        y = transport(x,h)
        new,original = y @ r,ref @ r
        a,_,d = metrics(x,y)
        errors.append((a,d))
        if previous is None:
            start = new
        else:
            change = new-last
            e = np.linalg.norm(change,axis=-1)
            c = np.linalg.norm(contrast(change),axis=-1)
            measures.append(((e*e).mean(),(c*c).mean(),e.max(),c.max()))
            delta = tiles(original-old)
            jumps.append(((delta[:,0]-delta[:,1])**2).sum(axis=-1).mean(axis=-1))
        previous,last,old = h,new,original
    h = np.array(headers)
    flags = (h[1:]!=h[:-1]).any(axis=-1)
    m = np.array(measures)
    a,d = np.array(errors).T
    print('path',int(hold),flags.sum(),*(f'{v:.12f}' for v in
          [*np.sqrt(m[:,:2].mean(axis=0)),*m[:,2:].max(axis=0),a.max(),d.max(),
           np.sqrt(((last-start)**2).sum(axis=-1).mean())]),
          count(headers[0],headers[-1]),((a>.01)|(d>.1)).sum())
    return h[1:],flags,np.array(jumps),np.sqrt(m[:,1].mean())


def main():
    table = Path(__file__).with_name('frame-hold.txt').read_text().splitlines()
    print('path hold changes endpoint_rms chord_rms endpoint_peak chord_peak angle relative return_rms return_headers failures')
    print('group refresh_changed retain_changed same_if_stable n contribution_x1e12 refresh_rms retain_rms')
    for arm,kind,field,_ in observations():
        print(arm,kind)
        p,s,x,u = trajectory(field,False)
        q,t,y,v = trajectory(field,True)
        for label,values in [('refresh',x),('retain',y)]:
            row, = [r.split() for r in table if r.startswith(f'{arm} {kind} slope_delta {label} ')]
            assert abs(np.sqrt(values.mean())-float(row[6]))<1e-12
        total = 0
        for i,j in ((0,0),(0,1),(1,0),(1,1)):
            for same in ([0,1] if i==j==0 else ['-']):
                mask = (s==i)&(t==j)
                if same!='-':
                    mask &= ((p==q).all(axis=-1)==same)
                if same==1:
                    assert (x[mask]==y[mask]).all()
                total += mask.sum()
                contribution = (y[mask]-x[mask]).sum()/x.size
                stats = [f'{np.sqrt(z[mask].mean()):.12f}' for z in (x,y)] if mask.any() else ['-','-']
                print('group',i,j,same,mask.sum(),f'{contribution*1e12:.9f}',*stats)
        assert total==26240
        print('smaller_refresh smaller_retain retention_penalty',u<np.sqrt(x.mean()),v<np.sqrt(y.mean()),v>u)


if __name__=='__main__':
    main()
