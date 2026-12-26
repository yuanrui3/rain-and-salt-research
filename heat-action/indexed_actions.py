"""Indexed separate-action ranks with a byte-aligned count and bit-packed savings."""
from action_blocks import F,L,N,START,EXTENDED,encode,read

LIMIT = 2**32-1
SPAN = 16
BASE = F+L


def layout(n):
    if type(n)!=int or not 0<=n<=LIMIT:
        raise ValueError('Invalid count')
    blocks,tail = divmod(n,N)
    # The first group starts at zero and has no entry.
    entries = max(0,(blocks-1)//SPAN)
    width = (12*SPAN*entries).bit_length()
    return blocks,tail,entries,width,4+(width*entries+7)//8


def sizes(n,short,longer):
    b,t,g,w,h = layout(n)
    if any(type(x)!=int or x<0 for x in (short,longer)) or short+longer>b:
        raise ValueError('Invalid block counts')
    return 4+2*n,4+58*b+2*t,h+58*b-12*short-11*longer+2*t


def write(values):
    n = len(values)
    b,t,g,w,h = layout(n)
    buf = bytearray(n.to_bytes(4,'little'))
    payload = bytearray()
    bits = fill = 0
    for i in range(b):
        if i and i%SPAN==0:
            saving = 58*i-len(payload)
            assert 0<=saving<2**w
            bits |= saving<<fill
            fill += w
            while fill>=8:
                buf.append(bits&255)
                bits >>= 8
                fill -= 8
        payload.extend(encode(values[N*i:N*(i+1)]))
    if fill:
        buf.append(bits)
    assert len(buf)==h
    for x in values[b*N:]:
        if type(x)!=int or not 0<=x<BASE:
            raise ValueError('Tail rank outside alphabet')
        payload.extend(x.to_bytes(2,'little'))
    return bytes(buf+payload)


def header(data):
    if type(data)!=bytes or len(data)<4:
        raise ValueError('Missing count')
    n = int.from_bytes(data[:4],'little')
    b,t,g,w,h = layout(n)
    if not h+46*b+2*t<=len(data)<=h+58*b+2*t:
        raise ValueError('Impossible size')
    if g*w%8 and data[h-1]>>(g*w%8):
        raise ValueError('Nonzero index padding')
    return n,b,t,w,h


def address(data,group,width,start):
    if group==0:
        return start
    offset,shift = divmod((group-1)*width,8)
    j = offset+4
    word = int.from_bytes(data[j:j+(width+shift+7)//8],'little')
    saving = (word>>shift)&((1<<width)-1)
    i = group*SPAN
    if saving>12*i:
        raise ValueError('Invalid savings')
    return start+58*i-saving


# Two thresholds in a common 47-byte space. Compare only to the first
# unequal byte, so skipping a block need not decode a wide integer.
FIRST = START.to_bytes(47,'big')
SECOND = (START+EXTENDED).to_bytes(47,'big')


def below(data,pos,threshold):
    for j,target in enumerate(threshold):
        if pos+j>=len(data):
            raise ValueError('Truncated prefix')
        byte = data[pos+j]
        if byte!=target:
            return byte<target
    return False


def skip_width(data,pos):
    if below(data,pos,FIRST):
        return 46
    return 47 if below(data,pos,SECOND) else 58


def lookup(data,k):
    """Local access on a trusted or previously validated stream."""
    n,b,t,w,h = header(data)
    if type(k)!=int or not 0<=k<n:
        raise IndexError('Cell outside stream')
    end = len(data)-2*t
    i,digit = divmod(k,N)
    if i==b:
        j = end+2*digit
        v = int.from_bytes(data[j:j+2],'little')
        if v>=BASE:
            raise ValueError('Invalid tail')
        return v
    group,skip = divmod(i,SPAN)
    pos = address(data,group,w,h)
    for _ in range(skip):
        if pos+46>end:
            raise ValueError('Truncated block')
        pos += skip_width(data,pos)
    values,after = read(data,pos)
    if after>end:
        raise ValueError('Block overlaps tail')
    return values[digit]


def validate(data):
    n,b,t,w,h = header(data)
    pos = h
    for i in range(b):
        if i%SPAN==0 and address(data,i//SPAN,w,h)!=pos:
            raise ValueError('Index and payload disagree')
        _,pos = read(data,pos)
    if pos+2*t!=len(data):
        raise ValueError('Unexpected payload length')
    for j in range(pos,len(data),2):
        if int.from_bytes(data[j:j+2],'little')>=BASE:
            raise ValueError('Invalid tail')
    return n
