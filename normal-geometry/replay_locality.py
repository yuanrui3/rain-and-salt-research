"""Co-locate anchor pairs and exceptions for exact replay of quantized rows."""
from frost_reuse import BASE,N,collect,encode,check,take
from statistics import mean
from unittest.mock import patch
import frost_reuse as prior


def fields(row):
    cov = list(row[:8])
    ice = [take(row,64+13*k,13) for k in range(8)]
    flags = ''
    data = ''.join(format(x,'08b') for x in cov[:2])+''.join(format(x,'013b') for x in ice[:2])
    for xs,width in ((cov,8),(ice,13)):
        for k in range(2,8):
            diff = xs[k]!=xs[k%2]
            flags += str(int(diff))
            if diff:
                data += format(xs[k],f'0{width}b')
    return flags,data


def pack(raw,b):
    assert len(raw)==BASE+21*N
    index = bytearray(raw[:BASE])
    body = ''
    for i in range(0,N,b):
        if i:
            addr = 8*BASE+16*((N-1)//b)+len(body)
            index.extend(addr.to_bytes(2,'big'))
        group = [fields(raw[BASE+21*j:BASE+21*(j+1)]) for j in range(i,min(N,i+b))]
        body += ''.join(x for x,y in group)+''.join(y for x,y in group)
    if 8*len(index)+len(body)>65536:
        raise ValueError('bit budget')
    body += '0'*(-len(body)%8)
    return bytes(index)+int(body,2).to_bytes(len(body)//8,'big')


def read(blob,b,i):
    touched = set()
    def get(p,n):
        touched.update(range(p//8,(p+n+7)//8))
        return take(blob,p,n)
    g,j = divmod(i,b)
    start = get(8*BASE+16*(g-1),16) if g else 8*BASE+16*((N-1)//b)
    p = start+12*min(b,N-g*b)
    for k in range(j+1):
        m = get(start+12*k,12)
        if k<j:
            p += 42+8*(m>>6).bit_count()+13*(m&63).bit_count()
    c = [get(p,8),get(p+8,8)]*4
    f = [get(p+16,13),get(p+29,13)]*4
    p += 42
    for xs,w in ((c,8),(f,13)):
        for k in range(2,8):
            if m&2048:
                xs[k] = get(p,w)
                p += w
            m <<= 1
    return bytes(c)+sum(x<<(13*(7-j)) for j,x in enumerate(f)).to_bytes(13,'big'),touched


def trace(blob,i):
    seen = set()
    class Traced(bytes):
        def __getitem__(self,k):
            if isinstance(k,slice):
                seen.update(range(*k.indices(len(self))))
            else:
                seen.add(k%len(self))
            return super().__getitem__(k)
    def traced_take(data,p,w):
        if isinstance(data,memoryview):
            assert data.strides==(-1,)
            seen.update(len(data)-1-k for k in range(p//8,(p+w+7)//8))
        return take(data,p,w)
    with patch.object(prior,'take',traced_take):
        row = prior.lookup(Traced(blob),2,i)
    return row,seen


def span(p,w):
    return set(range(p//8,(p+w+7)//8)) if w else set()


def oracle(rows):
    counts = []
    for row in rows:
        word = int.from_bytes(row[8:],'big')
        x = [(word>>(13*(7-k)))&8191 for k in range(8)]
        counts.append(tuple(sum(y[k]!=y[k%2] for k in range(2,8)) for y in (row[:8],x)))
    return counts


def expected(counts,i,b):
    def length(j):
        c,f = counts[j]
        return 42+8*c+13*f
    if b:
        g = i//b
        pos = 8*BASE+16*((N-1)//b)+sum(12+length(j) for j in range(g*b))
        row = pos+12*min(N-g*b,b)+sum(length(j) for j in range(g*b,i))
        idx = span(8*BASE+16*(g-1),16) if g else set()
        return idx|span(pos,12*(1+i%b))|span(row,length(i))
    g = i//8
    m,o,end = prior.layout(2)
    out = span(8*BASE+16*i,16)|span(8*prior.F+26*i,26)
    for start,index in ((prior.C,prior.CO),(m,o)):
        out |= span(8*start+48*g,6*(1+i%8))
        if g:
            out |= span(8*index+16*(g-1),16)
    c,f = counts[i]
    out |= span(8*(end+sum(a for a,_ in counts[:i])),8*c)
    total = end+sum(a for a,_ in counts)+(13*sum(z for _,z in counts)+7)//8
    out.update(total-1-j for j in span(13*sum(z for _,z in counts[:i]),13*f))
    return out


def stats(name,blob,sets):
    bytes_read = list(map(len,sets))
    lines = [len({(k+phase)//64 for k in s}) for s in sets for phase in range(64)]
    if name=='raw':
        assert mean(lines)==1+20/64
    print(name,len(blob),f'{mean(bytes_read):.4f}',max(bytes_read),f'{mean(lines):.4f}',max(lines))


def evaluate(raw):
    rows = [raw[i:i+21] for i in range(BASE,len(raw),21)]
    counts = oracle(rows)
    print('format payload mean_bytes peak_bytes mean_lines peak_lines')
    stats('raw',raw,[set(range(j,j+21)) for j in range(BASE,len(raw),21)])
    for b in (0,1,2,4,8):
        blob = pack(raw,b) if b else check(raw,2)
        assert blob[:BASE]==raw[:BASE]
        sets = []
        for i in reversed(range(N)):
            row,seen = read(blob,b,i) if b else trace(blob,i)
            assert row==rows[i]
            assert seen==expected(counts,i,b),(i,b,seen^expected(counts,i,b))
            assert BASE<=min(seen)<=max(seen)<len(blob)
            sets.append(seen)
        stats(f'block{b}' if b else 'separate',blob,sets)


def main():
    rows = collect()
    raw = encode([rows['own',k][0] for k in ('main','both')],13,4)
    print('training')
    evaluate(raw)
    zero = bytes(21)
    full = bytes(2)+bytes([255])*6+((1<<78)-1).to_bytes(13,'big')
    for name,pair in [('zero',(zero,zero)),('max',(full,full)),('alternating',(full,zero))]:
        print(name)
        evaluate(raw[:BASE]+b''.join(pair)*(N//2))


if __name__=='__main__':
    main()
