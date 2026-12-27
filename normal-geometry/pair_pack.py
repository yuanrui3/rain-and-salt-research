"""Independent scalar packing of all minimum-width passers."""
from math import asin, degrees, dist, fsum, hypot, sqrt
from pathlib import Path
import numpy as np
from score import observations
from pair_storage import restore


def pack(items,bits):
    # Low bits first, signed two's complement with the lowest value unused.
    scale = 2**(bits-1)-1
    mask = 2**bits-1
    pending = count = 0
    data = bytearray()
    for t in items:
        if abs(t)>1:
            raise ValueError('outside fixed range')
        pending |= (round(scale*t)&mask)<<count
        count += bits
        while count>=8:
            data.append(pending&255)
            pending >>= 8
            count -= 8
    assert count==0
    return data


def unpack(data,bits):
    scale = 2**(bits-1)-1
    pending = count = 0
    for byte in data:
        pending |= byte<<count
        count += 8
        while count>=bits:
            t = pending%(1<<bits)
            if t>scale:
                t -= 1<<bits
            assert abs(t)<=scale
            yield t/scale
            pending >>= bits
            count -= bits
    assert count==0


def encode(name,pairs):
    def two(a):
        x,y,z = a
        return (x/z,y/z) if name.startswith('slope') else (x,y)
    for u,v in pairs:
        if name.endswith('delta'):
            yield from two([(a+b)/2 for a,b in zip(u,v)])
            yield 32*(u[0]-v[0])
            yield 32*(u[1]-v[1])
        else:
            yield from two(u)
            yield from two(v)


def decode(name,values):
    def vec(x,y):
        if name.startswith('slope'):
            return tuple(a/hypot(x,y,1) for a in (x,y,1))
        return x,y,sqrt(1-x*x-y*y)
    it = iter(values)
    for x,y,u,v in zip(it,it,it,it,strict=True):
        if name=='slope_delta':
            h = (u/64,v/64,-(x*u+y*v)/64)
            s = sqrt((1-hypot(*h)**2)/(1+x*x+y*y))
            yield [tuple(a*s+k*b for a,b in zip((x,y,1),h)) for k in (1,-1)]
        elif name=='xy_delta':
            yield [vec(x+k*u/64,y+k*v/64) for k in (1,-1)]
        else:
            yield vec(x,y),vec(u,v)


def replay(name,bits,field):
    cells = field.transpose(0,2,1,3).reshape(-1,4,3).tolist()
    pairs = [(row[i],row[i+1]) for row in cells for i in (0,2)]
    data = pack(encode(name,pairs),bits)
    assert len(data)*8 == len(pairs)*4*bits
    recovered = list(decode(name,unpack(data,bits)))
    public = restore(field,name,bits,bits).transpose(0,2,1,3).reshape(-1,2,3)
    np.testing.assert_allclose(recovered,public,atol=1e-12,rtol=0)
    errors = [dist(a,b) for x,y in zip(pairs,recovered,strict=True) for a,b in zip(x,y)]
    def delta(p,q):
        return tuple((a-b)-(c-d) for a,b,c,d in zip(*p,*q))
    raw,err = [],[]
    for i in range(0,len(pairs),2):
        d = delta(*pairs[i:i+2])
        raw.append(hypot(*d)**2)
        err.append(dist(d,delta(*recovered[i:i+2]))**2)
    return len(data),degrees(2*asin(max(errors)/2)),sqrt(fsum(t*t for t in errors)/len(errors)),sqrt(fsum(err)/fsum(raw))


def main():
    fields = [b for _,_,_,b in observations()]
    table = Path(__file__).with_name('pair-storage.txt').read_text().splitlines()
    print('method bits_per_pair bytes_per_field max_angle rms relative')
    for line in table:
        if not line.startswith('summary '):
            continue
        _,name,_,size,width = line.split()
        b,c = map(int,width.split('/'))
        assert b==c and 4*b==int(size)
        results = [replay(name,b,x) for x in fields]
        count,angle,rms,relative = map(max,zip(*results))
        assert angle<=.01 and relative<=.1
        row = next(r for r in table if r.startswith(f'{name} {b} {c} '))
        np.testing.assert_allclose([angle,rms,relative],list(map(float,row.split()[4:7])),rtol=0,atol=1e-10)
        print(name,size,count,f'{angle:.9f}',f'{rms:.10f}',f'{relative:.9f}')
        if name.endswith('delta'):
            bad = [((.6,0,.8),(-.6,0,.8))]
            for check in (lambda:pack(encode(name,bad),b),
                          lambda:restore(np.array(bad)[:,:,None,:],name,b,c)):
                try:
                    check()
                except ValueError:
                    continue
                raise AssertionError('accepted overflow')


if __name__=='__main__':
    main()
