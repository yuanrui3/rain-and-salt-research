"""Conditional tile reuse and charged routing mask."""
from tile_reuse import encode,sources,TILE,take,late,lookup,SIZE
from score import recover
import numpy as np


def gates():
    answer = {}
    for arm,(a,b) in recover().items():
        x,y = a[2],b[2]
        np.testing.assert_allclose(x,y,rtol=0,atol=1e-12)
        assert np.array_equal(x>0,y>0) and np.array_equal(x[:,:2],x[:,2:])
        answer[arm] = [int(t) for t in np.any(x[:,:2]>0,axis=1)]
    return answer


def word(x,bits):
    assert 0<=x<1<<bits
    return f'{x:0{bits}b}' if bits else ''


def substream(label,records):
    n = len(records)
    if not n:
        return b''
    early = [a for a,b in records]
    keys = sorted(set(early))
    m = len(keys)
    distinct = len(set(early+[b for a,b in records]))
    full = (2*n).bit_length()+distinct*TILE+2*n*(distinct-1).bit_length()
    data = word(m,n.bit_length())
    data += ''.join(word(keys.index(a),(m-1).bit_length()) for a in early)
    data += ''.join(word(k,TILE) for k in keys)
    offsets = []
    same = headers = changes = 0
    payload = ''
    for a,b in records:
        offsets.append(len(payload))
        if a==b:
            same += 1
            payload += '0'
            continue
        mask,values = 0,''
        shift = TILE
        for j,w in enumerate([12]+[68]*16):
            shift -= w
            if (a>>shift)%2**w != (b>>shift)%2**w:
                mask += 1<<(16-j)
                values += word((b>>shift)%2**w,w)
                headers += j==0
                changes += j!=0
        payload += '1'+word(mask,17)+values
    combined = (len(data)+len(payload)+7)//8
    data += ''.join(word(o,18) for o in offsets)+payload
    data += '0'*(-len(data)%8)
    result = int(data,2).to_bytes(len(data)//8,'big')
    assert len(result)==combined+(18*n+7)//8 or len(result)==combined+(18*n)//8
    print(label,n,m,distinct,same,headers,changes,275*n,(full+7)//8,combined,len(result))
    return result


def route(mask,streams,i):
    flag = take(mask,i,1)
    ones = int.from_bytes(mask,'big').bit_count()
    prefix = take(mask,0,i).bit_count()
    n,k = (ones,prefix) if flag else (164-ones,i-prefix)
    data = streams[flag]
    first,start = lookup(data,k,n.bit_length(),n)
    offset = take(data,start+k*18,18)
    second,_ = late(data,start+18*n+offset,first,True)
    return first,second


def split(raw,flags):
    assert len(flags)==164
    mask = int(''.join(map(str,flags))+'0000',2).to_bytes(21,'big')
    rows = [(take(raw,2200*i,TILE),take(raw,2200*i+TILE,TILE)) for i in range(164)]
    streams = [substream(label,[row for row,f in zip(rows,flags) if f==j])
               for j,label in enumerate(('inactive','active'))]
    restored = []
    for i in reversed(range(164)):
        pair = route(mask,streams,i)
        assert pair==rows[i]
        restored.append(word(pair[0],TILE)+word(pair[1],TILE))
    assert int(''.join(reversed(restored)),2).to_bytes(SIZE,'big')==raw
    print('global split',len(encode(raw,'indexed')[0]),len(mask)+sum(map(len,streams)))


def main():
    groups = gates()
    print('stratum pairs unique_early unique_total same headers sites raw dictionary combined indexed')
    print('empty-active control')
    split(bytes(SIZE),[0]*164)
    for label,raw in sources():
        print(label)
        split(raw,groups[label.split('-')[0]])


if __name__=='__main__':
    main()
