"""Fixed-width universe, fixed count, least-significant bit first."""


def shape(n,width):
    if type(width)!=int or not 1<=width<=32 or type(n)!=int or not 1<=n<=2**width:
        raise ValueError('Invalid shape')
    low = ((1<<width)//n).bit_length()-1
    bits = n*low+n+(1<<(width-low))-1
    return low,bits,(bits+7)//8


def encode(words,width):
    n = len(words)
    low,_,size = shape(n,width)
    data = bytearray(size)
    previous = -1
    for i,x in enumerate(words):
        if type(x)!=int or not 0<=x<1<<width:
            raise ValueError('Invalid word')
        j = i+(x>>low)
        if j<=previous or (i and x<words[i-1]):
            raise ValueError('Unordered input')
        previous = j
        for k in range(low):
            p = low*i+k
            data[p//8] |= ((x>>k)&1)<<(p%8)
        p = n*low+j
        data[p//8] |= 1<<(p%8)
    return bytes(data)


def decode(data,n,width):
    low,bits,size = shape(n,width)
    if len(data)!=size or (bits%8 and data[-1]>>(bits%8)):
        raise ValueError('Bad payload length or padding')
    out = []
    for p in range(n*low,bits):
        if (data[p//8]>>(p%8))&1:
            i = len(out)
            if i>=n:
                raise ValueError('Extra marker')
            x = (p-n*low-i)<<low
            for k in range(low):
                j = low*i+k
                x |= ((data[j//8]>>(j%8))&1)<<k
            if x>=1<<width or (i and out[-1]>x):
                raise ValueError('Invalid reconstruction')
            out.append(x)
    if len(out)!=n:
        raise ValueError('Missing marker')
    return out


def independent(data,n,width):
    low = width-(n-1).bit_length()
    raw = ''.join(format(x,'08b')[::-1] for x in data)
    parts = raw[low*n:].split('1')
    assert len(parts)==n+1
    high = 0
    for i,run in enumerate(parts[:-1]):
        high += len(run)
        yield high*(1<<low)+int(raw[i*low:i*low+low][::-1] or '0',2)
