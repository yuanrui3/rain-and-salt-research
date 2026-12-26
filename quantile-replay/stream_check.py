"""Check joint byte order without relying on the original bit packer."""


def encode(branches,bits):
    if bits not in (1,4,8) or set(branches)!={-2,-3,-4}:
        raise ValueError('Expected three branches and a declared width')
    pending = used = n = 0
    raw = bytearray()
    for i in sorted(set().union(*branches.values())):
        for m in (-2,-3,-4):
            for k,value in sorted(branches[m].get(i,{}).items()):
                if not 0<=k<=720 or type(value)!=int or not 0<=value<1<<bits:
                    raise ValueError('Invalid coordinate or count')
                pending += value<<used
                used += bits
                n += 1
                if used==8:
                    raw.append(pending)
                    pending = used = 0
    if used:
        raw.append(pending)
    assert len(raw)==(bits*n+7)//8
    return bytes(raw),n


def compare(branches,bits,expected,count):
    actual,n = encode(branches,bits)
    if n!=count:
        raise ArithmeticError(('coordinates',n,count))
    if len(expected)!=len(actual):
        raise ArithmeticError(('bytes',len(actual),len(expected)))
    if actual!=expected:
        i = next(j for j,(a,b) in enumerate(zip(actual,expected)) if a!=b)
        raise ArithmeticError(('first byte',i,actual[i],expected[i]))
    return len(actual)
