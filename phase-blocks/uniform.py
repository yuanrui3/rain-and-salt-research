"""Fixed-length alternative. No phase grouping and no offset table."""
from blocks import FROZEN,LAYOUTS,SIZE,groups

WIDTH = dict(zip(LAYOUTS,(58,60,63),strict=True))


def write(values,liquid):
    groups(liquid)
    base = FROZEN+liquid
    if any(type(x)!=int or not 0<=x<base for x in values):
        raise ValueError('Invalid ranks')
    out = bytearray(len(values).to_bytes(4,'little'))
    step = WIDTH[liquid]
    full = len(values)//SIZE
    for j in range(full):
        chunk = values[j*SIZE:(j+1)*SIZE]
        word = sum(x*base**i for i,x in enumerate(chunk))
        out.extend(word.to_bytes(step,'little'))
    for x in values[full*SIZE:]:
        out.extend(x.to_bytes(2,'little'))
    return bytes(out)


def lookup(data,k,liquid):
    groups(liquid)
    if type(data)!=bytes or len(data)<4:
        raise ValueError('Missing count')
    n = int.from_bytes(data[:4],'little')
    if type(k)!=int or not 0<=k<n:
        raise IndexError('Cell outside archive')
    full,tail = divmod(n,SIZE)
    step = WIDTH[liquid]
    if len(data)!=4+full*step+2*tail:
        raise ValueError('Wrong length')
    b,i = divmod(k,SIZE)
    pos = 4+b*step
    base = FROZEN+liquid
    if b==full:
        start = pos+2*i
        value = int.from_bytes(data[start:start+2],'little')
        if value>=base:
            raise ValueError('Invalid tail rank')
        return value
    word = int.from_bytes(data[pos:pos+step],'little')
    if word>=base**SIZE:
        raise ValueError('Invalid block rank')
    return word//(base**i)%base
