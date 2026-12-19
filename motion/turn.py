"""Independent-site checks for apparent stability during a synthetic turn."""
import numpy as np

DEG = 1e-9
INT = 1e-10
STEP = np.pi/10
LAMPS = np.radians([0.,25.,-25.])
LIGHTS = np.stack((np.sin(LAMPS),np.zeros(3),np.cos(LAMPS)),axis=1)
B,U = [x.ravel() for x in np.meshgrid(np.radians([-20,0,20]),
                                      np.radians(np.arange(2.5,360.,5)),indexing='ij')]
IDS = np.arange(216)
MODES = ('Attached','Smooth','Sliding','Frozen')


def close(x,y,eps=INT):
    np.testing.assert_allclose(x,y,atol=eps,rtol=0)


def unit(v):
    return v/np.linalg.norm(v,axis=-1,keepdims=True)


def angle(x,y):
    close(np.linalg.norm(x,axis=-1),1)
    close(np.linalg.norm(y,axis=-1),1)
    sine = np.linalg.norm(np.cross(x,y),axis=-1)
    cosine = np.sum(x*y,axis=-1)
    result = np.degrees(np.arctan2(sine,cosine))
    chord = np.linalg.norm(x-y,axis=-1)
    close(result,2*np.degrees(np.arcsin(np.clip(chord/2,0,1))),DEG)
    return result


def frame(u):
    g = np.column_stack((np.cos(B)*np.sin(u),np.sin(B),np.cos(B)*np.cos(u)))
    e = np.column_stack((np.cos(u),np.zeros_like(u),-np.sin(u)))
    north = np.cross(g,e)
    close(np.cross(e,north),g)
    return g,e,north


def tilted(basis,u):
    g,e,north = basis
    a = .12*np.sin(5*u+B)
    c = .08*np.cos(3*u-2*B)
    return unit(g+a[:,None]*e+c[:,None]*north)


def view(k):
    t = k*STEP
    c,s = np.cos(t),np.sin(t)
    rot = np.array([[c,0,s],[0,1,0],[-s,0,c]])
    close(rot.T @ rot,np.eye(3))
    close(np.linalg.det(rot),1.)
    moved = [v @ rot.T for v in frame(U)]
    close(moved,frame(U+t))
    g = moved[0]
    # The orthographic ray sees the positive square root first.
    front = np.sqrt(np.maximum(0.,1-(g[:,0]**2+g[:,1]**2)))
    visible = g[:,2]>=.6
    alternative = (front>=.6)&(abs(g[:,2]-front)<INT)
    assert np.array_equal(visible,alternative)
    attached = tilted(frame(U),U) @ rot.T
    close(attached,tilted(moved,U))
    return rot,IDS[visible],{'Attached':attached,'Smooth':g,'Sliding':tilted(moved,U+t)}


def pair(first,second):
    p,i,left = first
    q,j,right = second
    keep = np.intersect1d(i,j)
    assert len(keep)>0 and np.array_equal(keep,IDS[np.isin(IDS,i)&np.isin(IDS,j)])
    assert ((left['Smooth'][keep,2]>=.6)&(right['Smooth'][keep,2]>=.6)).all()
    counts = [len(keep),len(np.setdiff1d(j,i)),len(np.setdiff1d(i,j)),216-len(np.union1d(i,j))]
    assert sum(counts)==216
    lamps = angle(LIGHTS @ p,LIGHTS @ q)
    stats = []
    for mode in MODES:
        a = left['Attached' if mode=='Frozen' else mode][keep]
        b = a if mode=='Frozen' else right[mode][keep]
        x,y = a @ p,b @ q
        ia,ib = [np.maximum(0,v @ LIGHTS.T) for v in (a,b)]
        close(ia,np.maximum(0,x @ (LIGHTS @ p).T))
        close(ib,np.maximum(0,y @ (LIGHTS @ q).T))
        diff = ib-ia
        if mode=='Attached':
            true = diff
            truth = tilted(frame(U),U)[keep]
            close(x,truth)
            close(y,truth)
        endpoint = .5*(angle(x,truth)+angle(y,truth))
        stats.append([angle(a,b).mean(),angle(x,y).mean(),endpoint.mean(),
                      *abs(diff).mean(0),*abs(diff-true).mean(0)])
    return counts,lamps,np.array(stats)


def run():
    assert len(U)==len(IDS) and len(set(zip(U,B)))==216
    views = [view(k) for k in range(20)]
    wrap = view(20)
    close(wrap[0],views[0][0])
    assert np.array_equal(wrap[1],views[0][1])
    for key in wrap[2]:
        close(wrap[2][key],views[0][2][key])
    records = []
    for k,v in enumerate(views):
        _,lamp,null = pair(v,v)
        close(lamp,0,DEG)
        close(null[:,:2],0,DEG)
        close(null[:,3:],0)
        records.append(pair(v,views[(k+1)%20]))
    counts,lamps,stats = map(np.array,zip(*records))
    assert np.array_equal(counts[:,1],np.roll(counts[:,0]+counts[:,2],-1)-counts[:,0])
    close(lamps,18.,DEG)
    a,s,l,f = stats.mean(0)
    print('retained entering exiting absent',*counts.sum(0))
    print('retained_per_pair',*counts[:,0])
    print('lamp_change_deg',*(f'{x:.9f}' for x in lamps.mean(0)))
    print('variant camera_deg object_deg endpoint_deg raw_0 raw_plus raw_minus error_0 error_plus error_minus')
    for mode,row in zip(MODES,(a,s,l,f),strict=True):
        print(mode,*(f'{x:.10f}' for x in row))
    print('frozen_less_camera_more_object',f[0]<a[0]-DEG and f[1]>a[1]+DEG)
    print('frozen_lower_raw_higher_error_each',*list((f[3:6]<a[3:6]-INT)&(f[6:]>a[6:]+INT)))
    print('smooth_tied_drift_wrong_endpoint',abs(a[1]-s[1])<=DEG and s[2]>DEG)
    print('PASS wraparound, visibility, identity, transport, angles and dot products')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
