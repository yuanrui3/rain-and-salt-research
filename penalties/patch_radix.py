"""Count and pack small fixed groups of non-power-of-two symbols."""
from math import lcm,log2
from patch_codec import K,N,SIZES,table_size


def width(m,k):
    return (m**k-1).bit_length()


def block(m):
    if m not in (K,N):
        raise ValueError('alphabet')
    k = 1
    while width(m,k+1)<=64:
        k += 1
    return k


def length(n,m,k):
    q,r = divmod(n,k)
    return (q*width(m,k)+width(m,r)+7)//8


def payload(values,m):
    k = block(m)
    output = bytearray()
    buffer = used = 0
    for pos in range(0,len(values),k):
        chunk = values[pos:pos+k]
        word = 0
        for x in reversed(chunk):
            if not 0<=x<m:
                raise ValueError('symbol')
            word = word*m+int(x)
        buffer |= word<<used
        used += width(m,len(chunk))
        while used>=8:
            output.append(buffer&255)
            buffer >>= 8
            used -= 8
    if used:
        output.append(buffer)
    return bytes(output)


def restore(data,n,m):
    k = block(m)
    if n<0 or len(data)!=length(n,m,k):
        raise ValueError('length')
    values = []
    source = iter(data)
    buffer = used = 0
    while len(values)<n:
        size = min(k,n-len(values))
        bits = width(m,size)
        while used<bits:
            buffer |= next(source)<<used
            used += 8
        word = buffer&((1<<bits)-1)
        buffer >>= bits
        used -= bits
        for _ in range(size):
            word,x = divmod(word,m)
            values.append(x)
        if word:
            raise ValueError('reserved')
    if buffer:
        raise ValueError('padding')
    return values


def thresholds(a,b,cost):
    period = 8*lcm(a,b)
    def delta(n):
        return length(n,N,b)-length(n,K,a)
    gain = delta(period)
    assert gain>0
    first = [r+period*max(0,1+(cost-delta(r))//gain) for r in range(period)]
    return period,min(first),max(first)-period+1


if __name__=='__main__':
    for m in (K,N):
        k = block(m)
        print('alphabet',m,k,width(m,k),f'{width(m,k)/k:.9f}',f'{log2(m):.9f}')
    for full in (0,1):
        cost = (1+full)*table_size('bitmap')
        for a in (1,block(K)):
            for b in (1,block(N)):
                print('cross',full,a,b,*thresholds(a,b,cost))
                for n in SIZES:
                    print(n,4+cost+length(n,K,a),4+length(n,N,b))
