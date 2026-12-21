"""Reconstruct original nibbles without the fold writer or its inverse."""
from math import comb
import zlib


def block(data,n):
    if not data:
        raise ValueError('empty block')
    k = data[0]
    if k>n:
        raise ValueError('blocks cannot have more than n entries')
    # Count full byte strings without calling the writer's width calculation.
    possibilities = comb(n,k)*14**k
    stop = 1
    while 256**(stop-1)<possibilities:
        stop += 1
    if len(data)<stop:
        raise ValueError('short block')
    index = 0
    for d in data[stop-1:0:-1]:
        index = 256*index+d
    if index>=possibilities:
        raise ValueError('outside code space')
    # Extract nonzero residues in reverse order, then work through a binary
    # decision tree. With m available places, C(m-1,k) sets omit the top.
    payload = []
    for _ in range(k):
        payload.append(index%14+1)
        index //= 14
    values = [0]*n
    for j in reversed(range(n)):
        skip = comb(j,k)
        if index>=skip:
            values[j] = payload.pop(0)
            index -= skip
            k -= 1
    if index or payload or k:
        raise ValueError('support mismatch')
    return values,data[stop:]


def decode(data,codec,modes):
    if len(data)==476:
        return data
    if modes==0:
        out = zlib.decompressobj(wbits=-15)
        raw = out.decompress(data,477)
        if len(raw)!=476 or out.unused_data or out.unconsumed_tail or not out.eof:
            raise ValueError('DEFLATE envelope')
        return raw
    tag = 0
    if modes!=1:
        tag,data = data[0],data[1:]
    if len(data)<32:
        raise ValueError('missing peak bytes')
    scales,data = data[:32],data[32:]
    sizes = [220,192,13,17] if codec=='Split' else [208,204,13,17]
    result = [bytearray(),bytearray()]
    for i,n in enumerate(sizes):
        a,data = block(data,n)
        b,data = block(data,n)
        choice,tag = tag%4,tag//4
        if choice>=modes:
            raise ValueError('mode out of range')
        fields = [[],[]]
        for u,v in zip(a,b,strict=True):
            if choice==3:
                # Unique residue making both a sum and a difference match.
                candidates = [x for x in range(15) if (2*x-u-v)%15==0]
                x, = candidates
                y = u-x
            else:
                x = u
                y = v+(0,1,-1)[choice]*u
            fields[0].append((x+7)%15)
            fields[1].append((y+7)%15)
        for side,digits in enumerate(fields):
            start = 16*side+4*i
            result[side].extend(scales[start:start+4])
            if n%2:
                digits.append(0)
            result[side].extend(x+16*y for x,y in zip(digits[::2],digits[1::2],strict=True))
    if data:
        raise ValueError('trailing bytes')
    return bytes(result[0]+result[1])


def check(original,streams,report):
    # Rebuild each reversible stream, supplying no original bytes to decode.
    import fold
    packed = iter(streams)
    assert next(packed).split()[0]=='zlib'
    table = {}
    for line in report[1:]:
        row = line.split()
        assert tuple(row[:5]) not in table
        table[tuple(row[:5])] = row[5:]
    total = 0
    for key,target in original.items():
        *ids,body = next(packed).split()
        assert tuple(ids)==key
        compressed = bytes.fromhex(body)
        assert decode_deflate(compressed)==target
        values = table.pop(key)
        for j,modes in enumerate((1,3,4,0)):
            if modes:
                data = fold.encode(target,key[2],modes)
            else:
                data = compressed if len(compressed)<476 else target
            assert decode(data,key[2],modes)==target
            assert int(values[j])==len(data)+4
            if modes in (3,4):
                selected = 'raw' if len(data)==476 else f'{data[0]:08b}'
                if selected!='raw':
                    selected = ''.join(str(int(selected[k:k+2],2)) for k in (6,4,2,0))
                assert selected==values[j+3]
            total += 1
    assert not table and next(packed,None) is None
    return total


def decode_deflate(data):
    if len(data)>=476:
        # Even excluded candidates must recover the original.
        reader = zlib.decompressobj(-15)
        result = reader.decompress(data,477)
        assert len(result)==476 and reader.eof and not reader.unused_data and not reader.unconsumed_tail
        return result
    return decode(data,None,0)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    from fold_archive import HERE,inputs
    from trace import inputs as replay
    def lines(name):
        return (HERE/name).read_text().splitlines()
    n = check(inputs(replay(),lines('pair_scores.txt')),lines('fold_candidates.txt'),lines('fold.txt'))
    assert n==3240
    print('PASS independent reconstruction of all',n,'indexed payloads')
