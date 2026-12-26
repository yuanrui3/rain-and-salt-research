"""Check an entire archive before using sparse reads on its immutable bytes."""
from blocks import FROZEN,SIZE,groups,read
from indexed import SPAN,LIMIT
from uniform import WIDTH


def validate(data,liquid,layout):
    table = groups(liquid)
    if type(data)!=bytes or len(data)<4 or layout not in ('fixed','indexed'):
        raise ValueError('Expected immutable archive and a known layout')
    n = int.from_bytes(data[:4],'little')
    full,tail = divmod(n,SIZE)
    begin_tail = len(data)-2*tail
    base = FROZEN+liquid
    if layout=='fixed':
        w = WIDTH[liquid]
        if begin_tail!=4+w*full:
            raise ValueError('Unexpected fixed payload length')
        bound = base**SIZE
        for pos in range(4,begin_tail,w):
            if int.from_bytes(data[pos:pos+w],'little')>=bound:
                raise ValueError('Unused rank')
    else:
        origin = 4+4*((full+SPAN-1)//SPAN)
        size = begin_tail-origin
        if not full*table[0].length<=size<=full*table[-1].length or len(data)-origin>LIMIT:
            raise ValueError('Unexpected indexed payload length')
        pos = origin
        for j in range(full):
            if j%SPAN==0:
                k = 4+4*(j//SPAN)
                if int.from_bytes(data[k:k+4],'little')!=pos-origin:
                    raise ValueError('Directory disagrees with decoded prefix')
            _,pos = read(data,liquid,pos)
        if pos!=begin_tail:
            raise ValueError('Unexpected end of packed blocks')
    for pos in range(begin_tail,len(data),2):
        if int.from_bytes(data[pos:pos+2],'little')>=base:
            raise ValueError('Tail rank outside layout')
    return n
