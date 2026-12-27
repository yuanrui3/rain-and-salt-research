"""Serialize the smallest passing record for each method. No frame side channel."""
from math import fsum,hypot
from pathlib import Path
import numpy as np
from pair_pack import encode,decode
from tile_frame import ANGLES,settings,rotation,metrics,observations,PAIRED


def frame(a,b):
    # Unit quaternion taking vertical to normalize(a,b,1).
    t = hypot(a,b,1)+1
    length = hypot(t,a,b)
    w,x,y = t/length,-b/length,a/length
    return np.array([[1-2*y*y,2*x*y,2*w*y],
                     [2*x*y,1-2*x*x,-2*w*x],
                     [-2*w*y,2*w*x,1-2*(x*x+y*y)]])


def formats(setting,f):
    name,b,c,s = setting
    h = 1 if name in PAIRED else s
    return [(f,1)]*2+[(b,s),(b,s),(c,h),(c,h)]*16


def pack(field,setting,f):
    parts = formats(setting,f)
    stream = bytearray()
    word = bits = 0
    for row in field:
        for i in (0,2):
            tile = row[i:i+2]
            x,y,z = map(fsum,tile.reshape(-1,3).T)
            n = 2**(f-1)-1
            header = [x/z,y/z]
            matrix = frame(*(round(n*t)/n for t in header))
            left,right = (tile @ matrix).tolist()
            body = encode(setting[0],zip(left,right))
            for t,(width,scale) in zip([*header,*body],parts,strict=True):
                assert abs(t)<=scale
                maximum = 2**(width-1)-1
                code = round(t/scale*maximum)+maximum
                word = word*2**width+code
                bits += width
                while bits>=8:
                    bits -= 8
                    stream.append(word>>bits)
                    word %= 1<<bits
    assert bits==0 and 8*len(stream)==328*sum(w for w,s in parts)
    return bytes(stream)


def read(data,setting,f):
    it = iter(data)
    parts = formats(setting,f)
    bits = word = 0
    result = []
    for _ in range(328):
        values = []
        for width,scale in parts:
            while bits<width:
                word = word*256+next(it)
                bits += 8
            bits -= width
            v = word>>bits
            word %= 1<<bits
            maximum = 2**(width-1)-1
            assert v<=2*maximum
            values.append(scale*(v-maximum)/maximum)
        local = np.array(list(decode(setting[0],values[2:]))).transpose(1,0,2)
        result.append(local @ frame(*values[:2]).T)
    assert not bits and next(it,None) is None
    return np.array(result).reshape(164,4,16,3)


def main():
    table = Path(__file__).with_name('tile-frame-checked.txt').read_text().splitlines()
    fields = list(observations())
    print('method scale f bytes peak relative')
    for name in (*PAIRED,'xy','slope'):
        rows = [r.split() for r in table if r.startswith('summary '+name+' ') and r.split()[4]=='20']
        least = min(int(row[-1]) for row in rows)
        for row in rows:
            if int(row[-1])!=least:
                continue
            _,_,s,width,_,_ = row
            setting, = [t for t in settings() if t[0]==name and t[-1]==float(s)]
            f = int(width)
            checks = []
            for angle in ANGLES:
                for arm,kind,_,field in fields:
                    x = field @ rotation(angle).T
                    data = pack(x,setting,f)
                    assert len(data)==least
                    y = read(data,setting,f)
                    a,_,d = metrics(x,y)
                    assert a<=.01 and d<=.1
                    prefix = f'{name} {s} {f} {angle} {arm} {kind} '
                    match, = [r.split() for r in table if r.startswith(prefix)]
                    np.testing.assert_allclose([a,d],list(map(float,match[7:9])),rtol=0,atol=1e-10)
                    checks.append((a,d))
            print(name,s,width,least,*(f'{v:.9f}' for v in map(max,zip(*checks))))


if __name__=='__main__':
    main()
