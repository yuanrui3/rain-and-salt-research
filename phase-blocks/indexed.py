"""Add one 32-bit payload offset per sixteen complete blocks and a direct tail."""
from struct import pack,unpack_from
from blocks import SIZE,FROZEN,groups,encode,read

SPAN = 16
LIMIT = 2**32-1


def write(values,liquid):
    groups(liquid)
    count = len(values)
    if count>LIMIT:
        raise OverflowError('Cell count outside this format')
    full = count//SIZE
    header = bytearray(pack('<I',count))
    payload = bytearray()
    for j in range(full):
        if j%SPAN==0:
            if len(payload)>LIMIT:
                raise OverflowError('Offset outside this format')
            header.extend(pack('<I',len(payload)))
        payload.extend(encode(values[j*SIZE:(j+1)*SIZE],liquid))
    for x in values[full*SIZE:]:
        if type(x)!=int or not 0<=x<FROZEN+liquid:
            raise ValueError('Invalid tail rank')
        payload.extend(pack('<H',x))
    if len(payload)>LIMIT:
        raise OverflowError('Payload outside this format')
    return bytes(header+payload)


def jump(data,pos,liquid):
    # Identify the byte length without converting the rank into 32 digits.
    for g in groups(liquid):
        end = pos+g.length
        if end>len(data):
            raise ValueError('Truncated block')
        word = int.from_bytes(data[pos:end],'big')
        if g.start<=word<g.stop:
            return end
    raise ValueError('Unused prefix')


def lookup(data,k,liquid):
    # Trusted encoder output. This local read does not validate skipped blocks.
    groups(liquid)
    if type(data)!=bytes or len(data)<4:
        raise ValueError('Missing header')
    count, = unpack_from('<I',data)
    if type(k)!=int or not 0<=k<count:
        raise IndexError('Cell outside archive')
    full,tail = divmod(count,SIZE)
    header = 4+4*((full+SPAN-1)//SPAN)
    if len(data)<header+2*tail or (full and unpack_from('<I',data,4)[0]!=0):
        raise ValueError('Invalid archive header')
    block,within = divmod(k,SIZE)
    if block==full:
        x, = unpack_from('<H',data,len(data)-2*tail+2*within)
        if x>=FROZEN+liquid:
            raise ValueError('Invalid tail')
        return x
    index,skip = divmod(block,SPAN)
    offset, = unpack_from('<I',data,4+4*index)
    pos = header+offset
    for _ in range(skip):
        pos = jump(data,pos,liquid)
    result,end = read(data,liquid,pos)
    if end>len(data)-2*tail:
        raise ValueError('Block overlaps tail')
    return result[within]
