"""Check counts, endpoints, independent byte ranks and concatenated decoding."""
from fractions import Fraction as Q
from random import Random
from blocks import groups,encode,read,FROZEN,SIZE,LAYOUTS

rng = Random(921)
lengths = {2218:(45,58,58),8082:(52,58,60),30723:(60,58,63)}
count = 0
for n in LAYOUTS:
    table = groups(n)
    widths = dict(zip(('liquid','frozen','mixed'),lengths[n],strict=True))
    cardinality = dict(liquid=n**32,frozen=FROZEN**32,
                       mixed=(n+FROZEN)**32-n**32-FROZEN**32)
    assert sum(cardinality.values())==(n+FROZEN)**32
    assert sum(Q(g.base**32,256**g.length) for g in table)<1
    for j,g in enumerate(table):
        assert g.length==widths[g.kind]
        assert 256**(g.length-1)<cardinality[g.kind]<=256**g.length
        assert g.start==sum(p.base**32*256**(g.length-p.length) for p in table[:j])
        for h in table[j+1:]:
            assert (h.start>>((h.length-g.length)*8))>=g.stop
    cases = []
    for v in (0,FROZEN-1,FROZEN,FROZEN+n-1):
        cases.append((v,)*32)
    for i in range(32):
        for a,b in ((0,FROZEN),(FROZEN+n-1,FROZEN-1)):
            cases.append(tuple(a if k!=i else b for k in range(32)))
    for g in table:
        for _ in range(128):
            values = [rng.randrange(g.offset,g.offset+g.base) for j in range(SIZE)]
            if g.kind=='mixed':
                values[0],values[-1] = FROZEN-1,FROZEN
            cases.append(tuple(values))
    chunks = []
    for v in cases:
        packet = encode(v,n)
        expected = 'frozen' if all(k<FROZEN for k in v) else 'liquid' if all(k>=FROZEN for k in v) else 'mixed'
        g = next(g for g in table if g.kind==expected)
        assert len(packet)==widths[expected]
        value = sum((k-g.offset)*g.base**j for j,k in enumerate(reversed(v)))
        assert int.from_bytes(packet,'big')==g.start+value
        chunks.append(packet)
        count += 1
    stream = b''.join(chunks)
    pos = 0
    for v in cases:
        decoded,pos = read(stream,n,pos)
        assert decoded==v
    assert pos==len(stream)
    mixed = next(g for g in table if g.kind=='mixed')
    for data in [b'',b'\xff'*mixed.length,mixed.start.to_bytes(mixed.length,'big'),
                 (mixed.stop-1).to_bytes(mixed.length,'big')]+[chunk[:-1] for chunk in chunks]:
        try:
            read(data,n)
        except ValueError:
            continue
        raise AssertionError('Bad encoding accepted')
print('PASS',count,'32-cell blocks, independent ranks, lengths, reserved ranges and truncation')

from pathlib import Path
note = Path(__file__).with_name('README.md').read_text()
for n,(a,b,c) in lengths.items():
    assert note.count(f'| {n:,} | {a} | {b} | {c} | 64 |')==1
assert lengths[30723][2]+4==67>64
for v,n in [((0,)*31,2218),((22507,)*32,2218),((-1,)*32,8082),((0,)*32,3)]:
    try:
        encode(v,n)
    except ValueError:
        continue
    raise AssertionError('Invalid block input accepted')
print('PASS format table and four invalid inputs')
