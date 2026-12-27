"""Bit-packed reuse of fixed-size material records, TileReusePlan.md."""
from material_record import TILE,SIZE,write
from score import observations
from rough_pair import fields

MODES = ('dictionary','flag','mask','combined','indexed')
WIDTHS = [12]+[68]*16


def code(x,bits):
    assert 0<=x<1<<bits
    return format(x,f'0{bits}b') if bits else ''


def pieces(tile):
    assert len(tile)==TILE
    return [tile[:12]]+[tile[j:j+68] for j in range(12,TILE,68)]


def book(items,n):
    ids = dict.fromkeys(items)
    for i,key in enumerate(ids):
        ids[key] = i
    w = (len(ids)-1).bit_length()
    return code(len(ids),n)+''.join(code(ids[x],w) for x in items)+''.join(ids)


def encode(raw,mode):
    assert mode in MODES and len(raw)==SIZE
    bits = code(int.from_bytes(raw,'big'),8*SIZE)
    tiles = [bits[i:i+TILE] for i in range(0,len(bits),TILE)]
    if mode=='dictionary':
        packed = book(tiles,9)
    else:
        early,late = tiles[::2],tiles[1::2]
        head = book(early,8) if mode in ('combined','indexed') else ''.join(early)
        records,offsets = [],[]
        pos = 0
        for a,b in zip(early,late,strict=True):
            offsets.append(pos)
            changed = [(x!=y,y) for x,y in zip(pieces(a),pieces(b),strict=True)]
            block = ''.join('1' if d else '0' for d,y in changed)+''.join(y for d,y in changed if d)
            if mode!='mask':
                block = '0' if a==b else '1'+block
            records.append(block)
            pos += len(block)
        index = ''.join(code(i,18) for i in offsets) if mode=='indexed' else ''
        packed = head+index+''.join(records)
    return int(packed+'0'*(-len(packed)%8),2).to_bytes((len(packed)+7)//8,'big'),len(packed)


def take(data,pos,width):
    assert pos>=0 and pos+width<=8*len(data)
    if not width:
        return 0
    stop = (pos+width+7)//8
    x = int.from_bytes(data[pos//8:stop],'big')
    return (x>>(8*stop-pos-width))%2**width


def lookup(data,i,n,count):
    size = take(data,0,n)
    assert 1<=size<=count and 0<=i<count
    w = (size-1).bit_length()
    key = take(data,n+i*w,w)
    assert key<size
    start = n+w*count
    return take(data,start+key*TILE,TILE),start+size*TILE


def late(data,pos,early,flag):
    if flag:
        if not take(data,pos,1):
            return early,pos+1
        pos += 1
    mask = take(data,pos,17)
    pos += 17
    left = TILE
    record = 0
    for i,width in enumerate(WIDTHS):
        left -= width
        if mask & (1<<(16-i)):
            word = take(data,pos,width)
            pos += width
        else:
            word = (early>>left)%2**width
        record = (record<<width)+word
    return record,pos


def query(data,i):
    early,start = lookup(data,i,8,164)
    pos = start+164*18+take(data,start+i*18,18)
    return early,late(data,pos,early,True)[0]


def decode(data,mode):
    out = []
    if mode=='dictionary':
        for i in range(328):
            t,end = lookup(data,i,9,328)
            out.append(t)
    else:
        if mode in ('combined','indexed'):
            early = []
            for i in range(164):
                t,pos = lookup(data,i,8,164)
                early.append(t)
        else:
            early = [take(data,i*TILE,TILE) for i in range(164)]
            pos = 164*TILE
        index = pos
        pos += 164*18 if mode=='indexed' else 0
        for i,a in enumerate(early):
            if mode=='indexed':
                assert pos==index+164*18+take(data,index+i*18,18)
            b,pos = late(data,pos,a,mode!='mask')
            out.extend((a,b))
        end = pos
    assert 0<=8*len(data)-end<8 and not take(data,end,8*len(data)-end)
    return int(''.join(code(t,TILE) for t in out),2).to_bytes(SIZE,'big')


def sources():
    for (arm,frost,a,_),(name,kind,u,_) in zip(observations(),fields(),strict=True):
        assert (arm,frost)==(name,kind)
        yield arm+'-'+frost,write(a,u)
