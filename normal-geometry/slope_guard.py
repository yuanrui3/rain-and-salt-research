"""Post-diagnostic interval stress. The angle bound is conditional on fit."""
from pathlib import Path
import numpy as np
from slope_bound import LIMIT,CHORD,bound
from hold_policy import rotated
from frame_hold import observations,step,count,metrics,contrast
from tile_frame import tiles
from pair_storage import unit,slope
from transport_hold import carry
from motion_paths import poses,NAMES


def attempt(t,h):
    local,q = rotated(t,h)
    a,b = local[:,0],local[:,1]
    m = unit(a+b)
    v = carry(a-b,m,False)[...,:2]
    p = slope(m)
    good = ((local[...,2]>0).all(axis=(1,2)) & (abs(v)<=CHORD).all(axis=(1,2))
            & (abs(p)<=LIMIT).all(axis=(1,2)))
    return good,q,p,v


def encode(field,prev,hold):
    t = tiles(field)
    proposal = slope(t.sum(axis=(1,2)))
    assert abs(proposal).max()<=1
    h = np.rint(proposal*31).astype(np.int16)
    if hold and prev is not None:
        keep = attempt(t,prev)[0]
        h[keep] = prev[keep]
    good,q,p,v = attempt(t,h)
    if not good.all():
        raise OverflowError('overflow',int((~good).sum()))
    ones = np.ones_like(p[...,:1])
    m = unit(np.concatenate((np.rint(p/LIMIT*511)*LIMIT/511,ones),axis=-1))
    u = np.concatenate((np.rint(v/CHORD*4095)*CHORD/4095,ones*0),axis=-1)
    d = carry(u,m,True)/2
    center = m*np.sqrt(1-(d*d).sum(axis=-1,keepdims=True))
    y = np.stack((center+d,center-d),axis=1) @ q.transpose(0,2,1)[:,None]
    return h,y.reshape(field.shape)


def measure(field,path,hold):
    previous = old = None
    changes = different = 0
    jumps,err = [],[]
    for r in poses(path):
        x = field @ r.T
        old,_ = step(x,'slope_delta',old,hold)
        h,y = encode(x,previous,hold)
        different += count(old,h)
        z = y @ r
        a,_,d = metrics(x,y)
        err.append((a,d))
        if previous is None:
            start = z
        else:
            changes += count(h,previous)
            jumps.append(np.linalg.norm(contrast(z-last),axis=-1))
        last,previous = z,h
    a,d = np.array(err).T
    assert a.max()<=bound(LIMIT)+1e-10
    return (different,changes,((a>.01)|(d>.1)).sum(),a.max(),d.max(),
            np.sqrt(np.mean(np.square(jumps))),np.max(jumps),np.sqrt(np.mean(((start-last)**2).sum(axis=-1))))


def main():
    rows = Path(__file__).with_name('motion-transfer-checked.txt').read_text().splitlines()
    fields = list(observations())
    print('path arm frost hold different changes failed angle relative rms peak return delta_rms delta_peak')
    for path in NAMES:
        for arm,kind,field,_ in fields:
            for hold in (0,1):
                key = f'{path} {arm} {kind} {hold}'
                line, = [r.split() for r in rows if r.startswith(key+' ') and r.split()[6]=='transport']
                try:
                    stats = measure(field,path,hold)
                except OverflowError as exc:
                    print(key,'rejected',exc)
                    continue
                change = [stats[5+i]-float(line[7+i]) for i in range(2)]
                print(key,*stats[:3],*(f'{v:.14f}' for v in [*stats[3:],*change]),flush=True)


if __name__=='__main__':
    main()
