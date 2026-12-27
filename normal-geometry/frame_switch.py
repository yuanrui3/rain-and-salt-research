"""Aligned code-boundary stress. Each tile has its own angle."""
import numpy as np
from pair_storage import PAIRED,restore,slope
from tile_frame import tiles,basis,rotation,observations


def compare(a,b):
    endpoint = a-b
    chord = endpoint[:,0]-endpoint[:,1]
    for v in (endpoint,chord):
        d = np.linalg.norm(v,axis=-1).reshape(328,-1)
        yield f'{np.sqrt(np.mean(d*d)):.12f} {d.max():.12f} {(d.max(axis=1)>1e-6).sum()}'


def run(field,name):
    t = tiles(field)
    f,b,c,s = (6,10,13,.125) if name in PAIRED else (8,14,14,.075)
    n = 2**(f-1)-1
    x,_,z = t.sum(axis=(1,2)).T
    angle = np.arctan(.5/n)-np.arctan2(x,z)
    headers,adaptive,held = [],[],[]
    for i,step in enumerate((-1e-8,1e-8)):
        r = np.stack([rotation(d) for d in np.degrees(angle+step)])
        rotated = t @ r.transpose(0,2,1)[:,None]
        a = slope(rotated.sum(axis=(1,2)))
        assert abs(a).max()<=1
        code = np.rint(n*a)
        assert (code[:,0]==i).all()
        headers.append(code)
        for h,records in [(code,adaptive),(headers[0],held)]:
            q = basis(h/n)
            local = rotated @ q[:,None]
            assert local[...,2].min()>0
            inverse = (q.transpose(0,2,1) @ r)[:,None]
            ref = restore(local,name,scale=s) @ inverse
            assert abs(ref-t).max()<=1e-12
            records.append(restore(local,name,b,c,s) @ inverse)
    y = (headers[0][:,1]!=headers[1][:,1]).sum()
    return y,list(compare(*adaptive)),list(compare(*held))


def main():
    print('method arm frost y_changes policy endpoint_rms max tiles chord_rms max tiles')
    for arm,kind,a,_ in observations():
        for name in (*PAIRED,'xy','slope'):
            change,free,fixed = run(a,name)
            print(name,arm,kind,change,'adaptive',*free)
            print(name,arm,kind,change,'fixed',*fixed)


if __name__=='__main__':
    main()
