"""Byte counts, bitwise independent index reconstruction and full reads."""
from pathlib import Path
from random import Random
from action_blocks import encode,F,L,SHORT,split
from indexed_actions import write,validate,lookup,sizes,layout,LIMIT,address,skip_width


def reject(call):
    try:
        call()
    except (ValueError,IndexError):
        return
    raise AssertionError('Invalid input accepted')


def inspect(values):
    buf = write(values)
    n = len(values)
    assert validate(buf)==n==int.from_bytes(buf[:4],'little')
    blocks = [encode(values[i:i+32]) for i in range(0,n-n%32,32)]
    width = (12*max(range(0,len(blocks),16),default=0)).bit_length()
    marks = [sum(58-len(b) for b in blocks[:i]) for i in range(16,len(blocks),16)]
    index = sum(x<<(width*i) for i,x in enumerate(marks))
    h = 4+(len(marks)*width+7)//8
    assert buf[4:h]==index.to_bytes(h-4,'little')
    assert buf[h:]==b''.join(blocks)+b''.join(v.to_bytes(2,'little') for v in values[n-n%32:])
    assert len(buf)==sizes(n,sum(len(x)==46 for x in blocks),sum(len(x)==47 for x in blocks))[2]
    assert tuple(lookup(buf,k) for k in range(n))==tuple(values)
    reject(lambda:lookup(buf,-1))
    reject(lambda:lookup(buf,n))
    return buf


rng = Random(166)
short = [F]*32
longer = [x+F for x in split(SHORT,L,32)]
other = [0,F]*16
types = [short,longer,other]
assert list(map(lambda v:len(encode(v)),types))==[46,47,58]
checked = 0
for n in (0,1,15,16,17,32,33,49,65):
    chunks = [rng.choice(types) for _ in range(n)]
    tail = [rng.randrange(F+L) for _ in range(31)]
    for t in (0,1,31):
        inspect(sum(chunks,[])+tail[:t])
        checked += 1
for t in range(32):
    inspect([rng.randrange(F+L) for _ in range(17*32+t)])
for v in types:
    inspect(v*33)
for b in (16,17,32,33):
    for s in range(b+1):
        for e in range(b+1-s):
            _,fixed,indexed = sizes(32*b+7,s,e)
            assert fixed-indexed==12*s+11*e-(0 if b==16 else 1 if b<=32 else 3)
sample = inspect(short*17+longer*16+other*2+[1,F])
for i in (4,5,6):
    damaged = bytearray(sample)
    damaged[i] ^= 1
    reject(lambda:validate(bytes(damaged)))
for x in (sample[:-1],sample+b'0',sample[:-2]+b'\xff\xff',sample[:3]):
    reject(lambda:validate(x))
for invalid in (-1,True,F+L):
    reject(lambda:write([invalid]))
    reject(lambda:write([invalid]*32))
for n in (-1,True,LIMIT+1):
    reject(lambda:layout(n))
# Determine all reachable prefix savings for small block counts directly.
possible = {0}
for i in range(1,129):
    possible = {x+y for x in possible for y in (0,11,12)}
    expected = set().union(*(set(range(11*k,12*k+1)) for k in range(i+1)))
    assert possible==expected
    if i>=10:
        assert len(possible)==12*i+1-55
# Up to the largest count, compare widths against all reachable drops
# around every power-of-two transition. No giant buffer is allocated.
for exponent in range(8,32):
    for g in (2**exponent//192,2**exponent//192+1):
        n = 32*(16*g+1)
        if n<=LIMIT:
            assert layout(n)[3]==(192*g-55).bit_length()
print('PASS',checked+36,'archives, every tail size, skipped prefixes, corruption controls and index widths')
rows = [line for line in Path(__file__).with_name('IndexedActions.md').read_text().split('## The same pond')[0].splitlines()
        if line.startswith('| ')][2:]
assert len(rows)==5
for row in rows:
    n,index,direct,fixed,shorter,extended,other_bytes = [int(k.strip().replace(',','')) for k in row.split('|')[1:-1]]
    b,t = divmod(n,32)
    g = len(range(16,b,16))
    bits = 0
    while 2**bits<192*g+1:
        bits += 1
    assert index==(bits*g+7)//8
    assert (direct,fixed,other_bytes)==sizes(n,0,0)
    assert shorter==sizes(n,b,0)[2] and extended==sizes(n,0,b)[2]
    assert fixed==4+58*b+2*t and shorter==4+index+46*b+2*t
    assert extended==4+index+47*b+2*t and other_bytes==fixed+index
    if n<2000:
        for chunk,expected in ((short,shorter),(longer,extended),(other,other_bytes)):
            assert len(write(chunk*b+[0]*t))==expected
assert fixed-shorter==388354 and n==1048576
for z,k in ((12,406),(11,443)):
    assert (k-1)*z<=index<k*z
assert layout(LIMIT)==(134217727,31,8388607,31,32505857)
assert sizes(LIMIT,0,0)[2]==7817134085
print('PASS five size rows, both crossover counts and maximum arithmetic')

# Check exact byte comparisons even if leading bytes agree almost to the end.
for rank in (0,SHORT-1,SHORT,L**32-1):
    payload = encode(tuple(F+j for j in split(rank,L,32)))
    for suffix in (b'',b'\0'*58,b'\xff'*58):
        assert skip_width(payload+suffix,0)==len(payload)
for i in range(32):
    for x in (0,F-1):
        payload = encode((F,)*i+(x,)+(0,)*(31-i))
        assert skip_width(payload,0)==58


class SliceOnly:
    # Generate a small slice of a virtual all-short index by bit position.
    def __init__(self,width):
        self.width = width

    def __getitem__(self,part):
        out = bytearray()
        for byte in range(part.start-4,part.stop-4):
            value = 0
            for j in range(8):
                entry,bit = divmod(byte*8+j,self.width)
                value |= ((192*(entry+1)>>bit)&1)<<j
            out.append(value)
        return bytes(out)


seen = set()
for w in range(8,32):
    g = min(8388607,(2**w-1)//192)
    assert layout(32*(16*g+1))[3]==w
    for j in range(max(1,g-7),g+1):
        h = layout(32*(16*g+1))[4]
        assert address(SliceOnly(w),j,w,h)==h+46*16*j
        seen.add((w,(j-1)*w%8))
print('PASS prefix boundaries and',len(seen),'width and alignment cases including 31-bit entries')

for byte in range(256):
    prefix = bytes([byte])
    if byte==0x21:
        reject(lambda:skip_width(prefix,0))
    else:
        assert skip_width(prefix,0)==(46 if byte<0x21 else 58)
assert skip_width(bytes.fromhex('2100'),0)==46
assert skip_width(bytes.fromhex('2130'),0)==47
assert skip_width(bytes.fromhex('21ff'),0)==58
print('PASS all first bytes and three lengths at the shared prefix')

# Same coordinate field with two traversal orders, all cells recovered.
for liquid,expected in ((F,1669),(F+L-1,1685)):
    field = [[liquid if r<16 else 0 for col in range(32)] for r in range(32)]
    row_bytes = write([x for row in field for x in row])
    col_bytes = write([field[r][col] for col in range(32) for r in range(32)])
    assert len(row_bytes)==expected and len(col_bytes)==1861
    assert validate(row_bytes)==validate(col_bytes)==1024
    for r,row in enumerate(field):
        for col,x in enumerate(row):
            assert lookup(row_bytes,32*r+col)==lookup(col_bytes,32*col+r)==x
assert sizes(1024,16,0)==(2052,1860,1669) and sizes(1024,0,0)==(2052,1860,1861)
note = Path(__file__).with_name('IndexedActions.md').read_text()
for row in ('| Rows | 2,052 | 1,860 | 1,669 |','| Columns | 2,052 | 1,860 | 1,861 |'):
    assert note.count(row)==1
print('PASS two fixed maps in both orders, 4096 coordinate reads')
