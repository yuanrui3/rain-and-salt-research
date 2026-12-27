"""Portable research streams for a fixed saturated depth grid."""
from bisect import bisect_right
from patch_range import groups,load_model,N,np

K = 2464
SIZES = (1,1024,4096,16384,65536,1048576)


def dictionary():
    name,_,_,(_,one,flag) = list(groups(load_model()))[-1]
    assert name=='joint'
    right = np.minimum(one,flag)
    i = 0
    starts,reps = [],[]
    while i<N:
        starts.append(i)
        centre = int(right[i])
        reps.append(centre)
        i = int(right[centre])+1
    assert len(reps)==K
    return starts,reps


def pack(values,bits):
    out = bytearray()
    word = used = 0
    for x in values:
        if not 0<=x<1<<bits:
            raise ValueError('field')
        word |= int(x)<<used
        used += bits
        while used>=8:
            out.append(word&255)
            used -= 8
            word >>= 8
    if used:
        out.append(word)
    return bytes(out)


def unpack(data,count,bits,limit):
    if len(data)!=(bits*count+7)//8:
        raise ValueError('length')
    src = iter(data)
    word = used = 0
    out = []
    for _ in range(count):
        while used<bits:
            word |= next(src)<<used
            used += 8
        x = word&((1<<bits)-1)
        if x>=limit:
            raise ValueError('reserved')
        out.append(x)
        used -= bits
        word >>= bits
    if word:
        raise ValueError('padding')
    return out


def table_size(layout):
    if layout=='array':
        return (14*K+7)//8
    if layout=='bitmap':
        return (N+7)//8
    raise ValueError('layout')


def table(values,layout):
    if len(values)!=K or not 0<=values[0]<=values[-1]<N or any(a>=b for a,b in zip(values,values[1:])):
        raise ValueError('table order')
    if layout=='array':
        return pack(values,14)
    bitmap = bytearray(N)
    for i in values:
        bitmap[i] = 1
    return pack(bitmap,1)


def encode(depths,layout,tables=None,full=False):
    header = len(depths).to_bytes(4,'little')
    if any(not isinstance(i,(int,np.integer)) or not 0<=i<N for i in depths):
        raise ValueError('depth')
    if layout=='direct':
        return header+pack(depths,14)
    table_size(layout)
    starts,reps = tables
    first = table(starts,layout)
    second = table(reps,layout)
    if starts[0]!=0 or not all(a<=c<b for a,b,c in zip(starts,starts[1:]+[N],reps)):
        raise ValueError('invalid cells')
    payload = pack((bisect_right(starts,i)-1 for i in depths),12)
    return header+(first if full else b'')+second+payload


def decode(data,layout,full=False):
    if len(data)<4:
        raise ValueError('header')
    n = int.from_bytes(data[:4],'little')
    if layout=='direct':
        return None,None,unpack(data[4:],n,14,N)
    size = table_size(layout)
    pos = 4
    def read():
        nonlocal pos
        block = data[pos:pos+size]
        pos += size
        if layout=='array':
            values = unpack(block,K,14,N)
        else:
            values = [i for i,v in enumerate(unpack(block,N,1,2)) if v]
        if len(values)!=K or any(a>=b for a,b in zip(values,values[1:])):
            raise ValueError('table structure')
        return values
    starts = read() if full else None
    reps = read()
    if full and (starts[0]!=0 or not all(a<=c<b for a,b,c in zip(starts,starts[1:]+[N],reps))):
        raise ValueError('invalid cells')
    labels = unpack(data[pos:],n,12,K)
    return starts,reps,[reps[i] for i in labels]


def crossing(cost):
    # Adding four entries increases the byte saving by exactly one.
    first = []
    for i in range(4):
        saved = (14*i+7)//8-(12*i+7)//8
        first.append(i+4*(cost+1-saved))
    return min(first),max(first)-3


if __name__=='__main__':
    for layout in ('array','bitmap'):
        for full in (False,True):
            cost = (1+int(full))*table_size(layout)
            print(layout,int(full),cost,*crossing(cost))
            for n in SIZES:
                payload = (12*n+7)//8
                print(n,payload,4+cost+payload,4+(14*n+7)//8)
