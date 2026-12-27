"""Separate the two quantizers under identical causal header decisions."""
from pathlib import Path
import numpy as np
from frame_hold import PATH,step,rotation,observations,PAIRED
from tile_frame import tiles,basis


def reconstruct(x,h,name):
    q = basis(h/31)[:,None]
    a,b = np.moveaxis(tiles(x) @ q,1,0)
    v = a[...,:2]-b[...,:2]
    p = (a[...,:2]+b[...,:2])/2
    if name=='slope_delta':
        p = p*2/(a[...,2:]+b[...,2:])
    pc = np.rint(p*4088)/4088
    vc = np.rint(v*131040)/131040
    for u,w in [(pc,vc),(pc,v),(p,vc),(p,v)]:
        if name=='slope_delta':
            dz = -(u*w).sum(axis=-1,keepdims=True)
            half = np.concatenate((w,dz),axis=-1)/2
            k = np.sqrt((1-(half**2).sum(axis=-1,keepdims=True))/(1+(u*u).sum(axis=-1,keepdims=True)))
            mid = np.concatenate((u*k,k),axis=-1)
            result = np.stack((mid+half,mid-half),axis=1)
        else:
            xy = np.stack((u+w/2,u-w/2),axis=1)
            result = np.concatenate((xy,np.sqrt(1-(xy**2).sum(axis=-1,keepdims=True))),axis=-1)
        yield result @ q.transpose(0,1,3,2)


def replay(field,name,hold):
    prior = None
    previous = {}
    peaks = []
    stats = []
    switches = []
    for angle in PATH:
        r = rotation(angle)
        x = field @ r.T
        header,ref = step(x,name,prior,hold)
        if prior is not None:
            switches.append((prior!=header).any(axis=-1))
        peak,row = [],[]
        for j,data in enumerate(reconstruct(x,header,name)):
            if j in (0,3):
                assert abs(data-tiles(ref if j==0 else x)).max()<1e-12
            d = np.linalg.norm(data-tiles(x),axis=-1).max()
            peak.append(np.degrees(2*np.arcsin(d/2)))
            y = data @ r
            if j in previous:
                jump = y-previous[j]
                row.append((((jump**2).sum(axis=-1)).mean(),
                            ((jump[:,0]-jump[:,1])**2).sum(axis=-1).mean(axis=1)))
            previous[j] = y
        prior = header
        peaks.append(peak)
        if row:
            stats.append(row)
    mask = np.array(switches)
    assert mask.shape==(80,328)
    values = []
    for j,entries in enumerate(zip(*stats)):
        e,c = zip(*entries)
        a = np.array(peaks)[:,j]
        values.append((np.sqrt(np.mean(e)),np.sqrt(np.mean(c)),a.max(),(a>.01).sum()))
        if j==0:
            c = np.array(c)
            split = [c[m].sum()/c.size for m in (mask,~mask)]
            groups = [mask.sum(),split[0]/c.mean(),np.sqrt(c[mask].mean()),np.sqrt(c[~mask].mean())]
    return values,np.array(split),groups


def main():
    rows = Path(__file__).with_name('frame-hold.txt').read_text().splitlines()
    print('control endpoint_rms chord_rms peak_angle violations')
    print('split changes share switch_rms stable_rms')
    print('difference switch_extra stable_extra chord_only_extra in units of 1e-12')
    for arm,kind,field,_ in observations():
        for name in PAIRED:
            effects = []
            for hold,label in enumerate(('refresh','retain')):
                key = f'{arm} {kind} {name} {label}'
                values,split,groups = replay(field,name,hold)
                ref, = [line.split() for line in rows if line.startswith(key+' ')]
                assert int(ref[4])==groups[0]
                np.testing.assert_allclose(values[0][:2],list(map(float,ref[5:7])),atol=1e-12,rtol=0)
                assert abs(split.sum()-values[0][1]**2)<1e-24
                effects.append(np.r_[split,values[2][1]**2])
                print(key)
                for k,(e,c,a,n) in zip(('both','center','chord','neither'),values):
                    print(k,f'{e:.12f}',f'{c:.12f}',f'{a:.10f}',n)
                print('split',groups[0],*(f'{v:.12f}' for v in groups[1:]))
            print('difference',*(f'{v:.9f}' for v in (effects[1]-effects[0])*1e12))


if __name__=='__main__':
    main()
