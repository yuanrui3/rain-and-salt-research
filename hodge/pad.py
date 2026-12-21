"""Change only the weight of replicated samples in BC5 endpoint selection."""
import numpy as np
import block_pair as codec
from blocks import palette


def choose(values,valid):
    values = np.asarray(values,float)
    if (values.shape!=(16,) or valid.shape!=(16,) or valid.dtype!=bool
            or not valid.any() or not np.all((0<=values)&(values<=1))):
        raise ValueError('invalid block')
    lo,hi = values.min()*255,values.max()*255
    best = np.inf
    for top,bot in ((np.rint(hi),np.rint(lo)),(np.ceil(hi),np.floor(lo))):
        for a,b in ((top,bot),(bot,top)):
            error = (values[:,None]-palette(a,b))**2
            loss = np.where(valid,error.min(1),0.).sum()
            if loss<best:
                best = loss
                bits = sum(int(j)<<(3*i) for i,j in enumerate(error.argmin(1)))
                block = bytes((int(a),int(b)))+bits.to_bytes(6,'little')
    return block


def indices(origin,bx,by):
    x = np.arange(16)%4+4*bx-origin[0]
    y = np.arange(16)//4+4*by-origin[1]
    inside = (x>=0)&(x<17)&(y>=0)&(y<13)
    return 13*x.clip(0,16)+y.clip(0,12),inside


def encode(normals,mode,origin):
    old = codec.encode(normals,mode,origin)
    payload = bytearray(old)
    changed = 0
    for field,uv in enumerate(codec.normal_pair.fields(normals,mode)):
        base = field*codec.BYTES
        low,high = np.frombuffer(old,'<f4',count=4,offset=base).reshape(2,2).astype(float)
        unit = np.divide(uv-low,high-low,out=np.zeros_like(uv),where=high>low).clip(0,1)
        for k in range(20):
            ids,valid = indices(origin,k%5,k//5)
            assert set(ids)==set(ids[valid])
            for c in range(2):
                start = base+16+16*k+8*c
                samples = unit[ids,c]
                previous = old[start:start+8]
                assert choose(samples,np.ones(16,bool))==previous
                current = choose(samples,valid)
                if current!=previous:
                    assert not valid.all() and current[:2]!=previous[:2]
                    assert not set(origin)<={0,3}, "audit corner multiplicities"
                    changed += 1
                    payload[start:start+8] = current
    return old,bytes(payload),changed
