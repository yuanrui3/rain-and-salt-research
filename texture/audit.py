"""Second reader and scorer for the frozen frost comparison.

Share the synthetic reference and packer. Read the serialized maps through
unpacked bit planes, reconstruct keys before interpolation, and use atan2.
"""
from pathlib import Path
from struct import unpack_from
import numpy as np
from measure import reference
from storage import pack
from test_storage import SIZES, IDS, ZERO

ROOT = Path(__file__).parent


def channel(raw):
    a,b = raw[:,:2].T.astype(float)
    bits = np.unpackbits(raw[:,2:],axis=1,bitorder='little').reshape(-1,16,3)
    k = bits@[1,2,4]
    a,b = a[:,None],b[:,None]
    step = (b-a)/np.where(a>b,7,5)
    v = a+(k-1)*step
    v = np.where((a<=b)&(k>=6),255*(k-6),v)
    return np.where(k==0,a,np.where(k==1,b,v))/255


def maps(blob,count):
    out = []
    for i in range(count):
        pos = 24600*i
        low,high = np.array(unpack_from('<6f',blob,pos)).reshape(2,3)
        x = np.frombuffer(blob,'u1',24576,pos+24).reshape(3072,8)
        planes = [channel(z).reshape(32,32,4,4).transpose(0,2,1,3).reshape(128,128)
                  for z in (x[:2048:2],x[1:2048:2],x[2048:])]
        unit = np.stack(planes,axis=-1)
        out.append((1-unit)*low+unit*high)
    return np.stack(out)


def read(blob,method):
    assert len(blob)==max(73896,SIZES[method]) and not any(blob[SIZES[method]:])
    m = maps(blob,16 if method=='full' else 3)
    if method in IDS:
        frames = dict(zip(IDS[method],m))
        if method=='anchored':
            frames[0] = np.broadcast_to(ZERO,(128,128,3))
    else:
        n = 2 if method=='centred' else 3
        w = np.array(unpack_from('<'+str(16*n)+'e',blob,73800)).reshape(16,n)
        offset = m[0] if n==2 else np.array(ZERO)
        frames = {i:offset+sum(v*b for v,b in zip(row,m[-n:])) for i,row in enumerate(w)}
    values = []
    for j in range(31):
        left = max(i for i in frames if 2*i<=j)
        right = min(i for i in frames if 2*i>=j)
        if left==right:
            values.append(frames[left])
        else:
            values.append(((2*right-j)*frames[left]+(j-2*left)*frames[right])/(2*(right-left)))
    return np.stack(values)


def quantile(x):
    y = np.sort(x.ravel())
    i,r = divmod(19*(len(y)-1),20)
    return (y[i]*(20-r)+y[min(i+1,len(y)-1)]*r)/20


def errors(values,y):
    x1,x2,r = np.moveaxis(values,-1,0)
    squared = x1*x1+x2*x2
    v = np.stack((x1,x2,np.sqrt(np.maximum(0.,1-squared))),axis=-1)
    v /= np.sqrt((v*v).sum(-1))[...,None]
    t = y[...,:3]
    clipped = np.clip(r,0,1)
    angle = np.rad2deg(np.arctan2(np.linalg.norm(np.cross(v,t),axis=-1),(v*t).sum(-1)))
    scalar = abs(clipped-y[...,3])
    out = []
    for part in (slice(1,31,2),0,30):
        out.extend([quantile(angle[part]),quantile(scalar[part])])
    dn = np.diff(v[::2],axis=0)-np.diff(t[::2],axis=0)
    dr = np.diff(clipped[::2],axis=0)-np.diff(y[::2,...,3],axis=0)
    return out+[quantile(np.linalg.norm(dn,axis=-1)),quantile(abs(dr)),
                np.count_nonzero(squared>1),np.count_nonzero(clipped!=r)]


def run():
    lines = iter((ROOT/'results.txt').read_text().splitlines())
    assert next(lines)=='method used padded'
    for method,size in SIZES.items():
        assert next(lines)==f'{method} {size} {max(73896,size)}'
    assert next(lines).split()[:4]==['phase','method','mid_deg','mid_r']
    scores = {}
    for phase in range(72814,72822):
        y = reference(phase)
        keys = np.delete(y[::2],2,axis=-1)
        for name in SIZES:
            fields = next(lines).split()
            assert fields[:2]==[str(phase),name]
            observed = errors(read(pack(keys,name),name),y)
            np.testing.assert_allclose(observed,list(map(float,fields[2:])),rtol=0,atol=1e-10)
            scores.setdefault(name,[]).append(observed)
    a,b,c,f = (np.array(scores[k]) for k in ('centred','anchored','offset','full'))
    assert np.all(a[:,0]>b[:,0]) and np.all(a[:,1]<b[:,1])
    assert next(lines)=='joint_wins 0'
    for name,v in [('centred',a),('anchored',b)]:
        row = next(lines).split()
        assert row[:2]==['worst',name]
        np.testing.assert_allclose(v[:,:2].max(0),list(map(float,row[2:])),atol=1e-10,rtol=0)
    assert list(lines)==['retain_anchored_direct']
    assert np.all(c[:,6:8]<f[:,6:8]) and np.all(f[:,:2]<c[:,:2])
    assert np.all(c[:,4:6]>b[:,4:6]) and np.all(c[:,1]<b[:,1]) and (c[:,0]<b[:,0]).sum()==3
    assert all(np.max(np.array(s)[:,8:])==0 for s in scores.values())
    table = [line.split('|')[2:-1] for line in (ROOT/'Results.md').read_text().splitlines()
             if line.startswith('| ') and line.split('|')[2].strip().isdigit()]
    assert len(table)==5
    for row,(name,v) in zip(table,scores.items()):
        assert int(row[0])==max(73896,SIZES[name])
        values = np.median(v,axis=0)[[0,1,6,7]]
        assert [x.strip() for x in row[1:]]==[format(x,'.5f' if j==0 else '.6f')
                                             for j,x in enumerate(values)]
    assert np.all(b[:,2:4]==0) and np.all(c[:,2:4]==0)
    assert format(np.median(a[:,2]),'.5f')=='0.30651'
    print('PASS independent payload reader, 40 rows, endpoint and change errors, primary decision')


if __name__=='__main__':
    run()
