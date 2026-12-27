"""Bit-string oracle and exhaustive crossing checks."""
from math import ceil,log
from pathlib import Path
from patch_radix import payload,restore,block,width


def size(m,k):
    return ceil(log(m,2)*k)


def reference(x,m,k):
    parts = []
    for j in range(0,len(x),k):
        group = x[j:j+k]
        value = sum(a*m**i for i,a in enumerate(group))
        parts.append(format(value,'0'+str(size(m,len(group)))+'b')[::-1])
    s = ''.join(parts)
    return int(s[::-1] or '0',2).to_bytes((len(s)+7)//8,'little')


def read(data,n,m,k):
    s = ''.join(format(b,'08b')[::-1] for b in data)
    pos = 0
    result = []
    for j in range(0,n,k):
        count = min(k,n-j)
        end = pos+size(m,count)
        value = int(s[pos:end][::-1],2)
        result.extend(value//(m**i)%m for i in range(count))
        pos = end
    assert '1' not in s[pos:]
    return result


def reject(data,n,m):
    try:
        restore(data,n,m)
    except ValueError:
        return
    raise AssertionError('malformed payload accepted')


def check():
    rows = iter(Path(__file__).with_name('patch-radix.txt').read_text().splitlines())
    for m,k in ((2464,5),(11017,4)):
        assert block(m)==k and m**k<=2**64<m**(k+1)
        for t in range(1,k+1):
            assert 2**(width(m,t)-1)<m**t<=2**width(m,t)
            raw = reference([0]*t,m,k)
            reject((m**t).to_bytes(len(raw),'little'),t,m)
            reject(raw[:-1],t,m)
            reject(raw+b'\0',t,m)
            if size(m,t)%8:
                reject((1<<size(m,t)).to_bytes(len(raw),'little'),t,m)
        for x in [list(range(m)),list(reversed(range(m)))]+[[0,m-1]*k+[m-1]*i for i in range(k)]+[[]]:
            data = payload(x,m)
            assert data==reference(x,m,k)
            assert read(data,len(x),m,k)==restore(data,len(x),m)==x
        row = next(rows).split()
        assert row[:4]==['alphabet',str(m),str(k),str(size(m,k))]
        assert abs(float(row[4])-size(m,k)/k)<1e-9 and abs(float(row[5])-log(m,2))<1e-9
    def lengths(n,m,k):
        return ceil(((n//k)*size(m,k)+size(m,n%k))/8)
    for full in (0,1):
        for a in (1,5):
            for b in (1,4):
                row = next(rows).split()
                assert row[:4]==['cross',str(full),str(a),str(b)]
                period,first,lasting = map(int,row[4:])
                def pair(n):
                    return [4+(1+full)*1378+lengths(n,2464,a),4+lengths(n,11017,b)]
                def better(n):
                    p,q = pair(n)
                    return p<q
                assert next(n for n in range(50000) if better(n))==first
                assert max(n for n in range(lasting+2*period+1) if not better(n))+1==lasting
                for n in (1,1024,4096,16384,65536,1048576):
                    assert list(map(int,next(rows).split()))==[n,*pair(n)]
    assert not list(rows)


if __name__=='__main__':
    check()
