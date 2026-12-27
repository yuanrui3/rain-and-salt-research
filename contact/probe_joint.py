"""Exact finite-box collisions with coupled slopes and roughness."""
import numpy as np
from wash_alias import material,reference,replay,neural
from probe_noise import regions,PAIRS


def attributes(mode):
    points = [pt for pt in reference.POINTS for _ in range(17)]
    f = np.tile(np.arange(17)/16,221)
    primary = material(mode,points,f)
    if mode=='neural':
        other = neural(points,f,replay.NET)
    elif mode=='reference':
        other = np.array([reference.surface(x,y,z) for (x,y),z in zip(points,f,strict=True)])
    else:
        other = np.array([(0.,0.,1.,.09+.42*z) for z in f])
    for field in (primary,other):
        assert np.all(field[:,2]>0)
        slope = field[:,:2]/field[:,2:3]
        assert abs(slope).max()<=.21+1e-12
        yield np.column_stack((field[:,3],((slope+.21)/.42).clip(0,1))).reshape(221,17,3)


def codes(field,bits):
    x = np.floor(field*((1<<bits)-1)+.5).astype(np.int64)
    y = np.floor(field[:,:,0]*((1<<(3*bits))-1)+.5).astype(np.int64)
    return np.concatenate((x,y[:,:,None]),axis=2)


def scores(data,sets):
    # Replicate one in-set site to make clipped boundary groups rectangular.
    n = max(map(len,sets))
    ids = np.array([(*row,*([row[0]]*(n-len(row)))) for row in sets])
    rows = data[ids]
    result = np.empty((len(sets),len(PAIRS),3),dtype=np.int64)
    for k,(i,j) in enumerate(PAIRS):
        gap = np.abs(rows[:,:,None,i,:]-rows[:,None,:,j,:])
        result[:,k,0] = gap[:,:,:,0].min(axis=(1,2))
        result[:,k,1] = np.maximum(np.maximum(gap[:,:,:,0],gap[:,:,:,1]),gap[:,:,:,2]).min(axis=(1,2))
        result[:,k,2] = gap[:,:,:,3].min(axis=(1,2))
    assert np.all(result[:,:,0]<=result[:,:,1])
    return result


def witness(data,sets,fail):
    if not fail.any():
        return ['none']
    c,k = np.argwhere(fail)[0]
    i,j = PAIRS[k]
    for s in sets[c]:
        for t in sets[c]:
            a,b = data[s,i,:3],data[t,j,:3]
            if np.max(abs(a-b))<=2:
                z = (a+b)//2
                assert np.max(abs(z-a))<=1 and np.max(abs(z-b))<=1
                return [c,i,j,s,t,*a,*b,*z]
    raise AssertionError('missing witness')


def main():
    groups = regions()
    print('mode bits region radius sets scalar_pass joint_pass wide_pass scalar_pairs joint_pairs wide_pairs')
    for mode in ('neural','reference','base'):
        fields = tuple(attributes(mode))
        for bits in (4,6,8,10,12):
            a,b = (codes(v,bits) for v in fields)
            print('differences',mode,bits,*np.sum(a!=b,axis=(0,1)))
            for name,sets in groups.items():
                d = scores(a,sets)
                for r in (0,1):
                    fail = d<=2*r
                    if mode=='base':
                        np.testing.assert_array_equal(fail[:,:,0],fail[:,:,1])
                    print(mode,bits,name,r,len(sets),*(~fail.any(axis=1)).sum(axis=0),*fail.sum(axis=(0,1)))
                    if bits==8 and r==1:
                        print('example',mode,name,*witness(a,sets,fail[:,:,1]))


if __name__=='__main__':
    main()
