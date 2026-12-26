"""Fixed six-byte wrapper and a separate decoding path for the storage check."""
from ordered import shape,encode,decode
from layout_check import read,serialize

NAMES = ('Raw','Columns','Interleaved')


def pack(records,width,name):
    raw = serialize(records,width)
    n = len(records)
    if width not in (16,24,32) or not 2<=n<=(1<<width)//2:
        raise ValueError('Unsupported layout dimensions')
    header = n.to_bytes(4,'little')+bytes((width,NAMES.index(name)))
    if name=='Raw':
        body = raw
    elif name=='Columns':
        ends,centers = read(raw,width)
        body = encode(ends[:-1],width)+encode(centers,width)
    else:
        stream = [x for e,q in records for x in (q,e)][:-1]
        body = encode(stream,width)
    return header+body


def unpack(packet):
    if len(packet)<6:
        raise ValueError('Truncated wrapper')
    n = int.from_bytes(packet[:4],'little')
    width,tag = packet[4:6]
    if width not in (16,24,32) or tag>=len(NAMES) or not 2<=n<=(1<<width)//2:
        raise ValueError('Invalid layout dimensions')
    body = packet[6:]
    if tag==0:
        if len(body)!=(2*n-1)*(width//8):
            raise ValueError('Raw length mismatch')
        ends,centers = read(body,width)
    elif tag==1:
        size = shape(n-1,width)[2]
        ends = decode(body[:size],n-1,width)+[(1<<width)-1]
        centers = decode(body[size:],n,width)
    else:
        words = decode(body,2*n-1,width)
        ends,centers = words[1::2]+[(1<<width)-1],words[::2]
    if any(x>=y for x,y in zip(ends,ends[1:])):
        raise ValueError('Empty record')
    return list(zip(ends,centers,strict=True)),width,NAMES[tag]
