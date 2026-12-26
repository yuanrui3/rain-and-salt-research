"""Byte-aligned prefix ranges for blocks of already encoded pond states."""
from functools import lru_cache
from dataclasses import dataclass

FROZEN = 20289
SIZE = 32
LAYOUTS = (2218,8082,30723)


def width(count):
    if type(count)!=int or count<=0:
        raise ValueError('Expected a positive integer')
    return ((count-1).bit_length()+7)//8


@dataclass(frozen=True)
class Group:
    kind: str
    base: int
    offset: int
    length: int
    start: int
    stop: int


@lru_cache(maxsize=4,typed=True)
def groups(liquid):
    if type(liquid)!=int or liquid not in LAYOUTS:
        raise ValueError('Unknown table')
    spec = [('liquid',liquid,FROZEN),('frozen',FROZEN,0),('mixed',liquid+FROZEN,0)]
    prior = end = 0
    result = []
    for kind,base,offset in sorted(spec,key=lambda row:row[1]):
        count = base**SIZE
        length = width(count)
        start = end*256**(length-prior)
        end = start+count
        if end>256**length:
            raise ArithmeticError('Insufficient prefix space')
        result.append(Group(kind,base,offset,length,start,end))
        prior = length
    return tuple(result)


def classify(values):
    if min(values)>=FROZEN:
        return 'liquid'
    if max(values)<FROZEN:
        return 'frozen'
    return 'mixed'


def encode(values,liquid):
    table = groups(liquid)
    if len(values)!=SIZE or any(type(v)!=int or not 0<=v<FROZEN+liquid for v in values):
        raise ValueError('Expected a complete block of valid ranks')
    kind = classify(values)
    group = next(g for g in table if g.kind==kind)
    index = 0
    for x in values:
        index = index*group.base+(x-group.offset)
    return (group.start+index).to_bytes(group.length,'big')


def read(data,liquid,pos=0):
    if not isinstance(data,bytes) or type(pos)!=int or not 0<=pos<=len(data):
        raise ValueError('Expected a byte stream and an offset')
    for group in groups(liquid):
        end = pos+group.length
        if end>len(data):
            raise ValueError('Truncated block')
        value = int.from_bytes(data[pos:end],'big')
        if group.start<=value<group.stop:
            index = value-group.start
            values = []
            for _ in range(SIZE):
                index,digit = divmod(index,group.base)
                values.append(group.offset+digit)
            if index or classify(values)!=group.kind:
                raise ValueError('Noncanonical block')
            return tuple(reversed(values)),end
    raise ValueError('Unused prefix')
