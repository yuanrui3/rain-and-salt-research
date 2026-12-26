"""Self-delimiting whole-byte blocks for the 2781-rank separate-action table."""
F = 20289
L = 2781
N = 32


def counts(f,l,n,short,long):
    if not (f>0 and l>0 and n>0 and 0<short<short+1<long):
        raise ValueError('Invalid alphabet or widths')
    liquids = l**n
    others = (f+l)**n-liquids
    excess = liquids*256**(long-short)+others-256**long
    gain = 255*256**(long-short-1)
    extend = max(0,-(-excess//gain))
    if extend>liquids:
        raise ValueError('Not enough space')
    return liquids-extend,extend,others


def number(digits,base):
    v = 0
    for d in digits:
        v = v*base+d
    return v


def split(v,base,n):
    if not 0<=v<base**n:
        raise ValueError('Unused code')
    out = []
    for _ in range(n):
        v,d = divmod(v,base)
        out.append(d)
    return tuple(reversed(out))


def others_rank(values,f,l):
    # First frozen position i, then the liquid prefix, frozen digit and arbitrary suffix.
    b = f+l
    p = 0
    start = 0
    for i,x in enumerate(values):
        width = b**(len(values)-i-1)
        if x<f:
            return start+(p*f+x)*width+number(values[i+1:],b)
        start += l**i*f*width
        p = p*l+x-f
    raise ValueError('All liquid')


def others_unrank(v,f,l,n):
    b = f+l
    for i in range(n):
        width = b**(n-i-1)
        span = l**i*f*width
        if v<span:
            head,tail = divmod(v,width)
            p,x = divmod(head,f)
            return tuple(f+d for d in split(p,l,i))+(x,)+split(tail,b,n-i-1)
        v -= span
    raise ValueError('Unused code')


SHORT,EXTENDED,OTHER = counts(F,L,N,46,58)
START = SHORT*256
LAST = (START+EXTENDED)*256**11


def encode(values):
    if len(values)!=N or any(type(x)!=int or not 0<=x<F+L for x in values):
        raise ValueError('Invalid rank block')
    if min(values)>=F:
        rank = number((x-F for x in values),L)
        if rank<SHORT:
            return rank.to_bytes(46,'big')
        return (START+rank-SHORT).to_bytes(47,'big')
    return (LAST+others_rank(values,F,L)).to_bytes(58,'big')


def read(data,pos=0):
    if type(data)!=bytes or type(pos)!=int or not 0<=pos<=len(data):
        raise ValueError('Invalid stream')
    def word(size):
        if pos+size>len(data):
            raise ValueError('Truncated')
        return int.from_bytes(data[pos:pos+size],'big')
    v = word(46)
    if v<SHORT:
        rank,n = v,46
    else:
        v = word(47)-START
        if v>=EXTENDED:
            return others_unrank(word(58)-LAST,F,L,N),pos+58
        rank,n = v+SHORT,47
    return tuple(F+x for x in split(rank,L,N)),pos+n
