"""Optional exact per-tick detail for a single known contact summary."""
from itertools import accumulate,groupby
from math import comb
from window_rank import integer,load_patterns,rank
from window_summary import pack


def cuts(parts):
    """Rank positive compositions in colex order on interior cuts."""
    return sum(comb(v-1,j) for j,v in enumerate(accumulate(parts[:-1]),1))


def compose(total,parts,index):
    if parts==0:
        if total or index:
            raise ValueError('invalid empty composition')
        return []
    if not 1<=parts<=total or not 0<=index<comb(total-1,parts-1):
        raise ValueError('invalid composition')
    j = parts-1
    if not j:
        return [total]
    v = total-2
    term = comb(v,j)
    ends = [total]
    while j:
        if term<=index:
            index -= term
            ends.append(v+1)
            if j==1:
                break
            term = term*j//v
            j -= 1
        else:
            term = term*(v-j)//v
        v -= 1
    assert index==0
    ends.append(0)
    ends.reverse()
    return [b-a for a,b in zip(ends,ends[1:])]


def free_count(w):
    rank(w)
    stop = w.start if w.last is None else w.last+1
    return w.clear_from-w.start-w.loaded-int(w.clear_from>stop)


def cardinality(w):
    return load_patterns(w)<<free_count(w)


def gap_count(w):
    if w.runs<=1:
        return 1
    return comb(w.last-w.first-w.loaded,w.runs-2)


def encode(flags,start=0):
    w = pack(start,flags)
    middle = '' if not w.runs else flags[w.first-start:w.last-start+1]
    parts = [len(list(run)) for _,run in groupby(middle,lambda ch:ch=='L')]
    address = cuts(parts[::2])*gap_count(w)+cuts(parts[1::2])
    bits = 0
    for flag in flags[:max(0,w.clear_from-start-1)]:
        if flag!='L':
            bits = bits*2+int(flag=='C')
    return w,address,(address<<free_count(w))+bits


def binary(w,address):
    if integer(address)>=load_patterns(w):
        raise ValueError('unused load pattern')
    if not w.runs:
        return '0'*(w.stop-w.start)
    a,b = divmod(address,gap_count(w))
    on = compose(w.loaded,w.runs,a)
    off = compose(w.last-w.first+1-w.loaded,w.runs-1,b)
    chunks = ['1'*i+'0'*j for i,j in zip(on,off+[0],strict=True)]
    return '0'*(w.first-w.start)+''.join(chunks)+'0'*(w.stop-w.last-1)


def decode(w,code):
    if integer(code)>=cardinality(w):
        raise ValueError('unused flag pattern')
    free = free_count(w)
    mask = binary(w,code>>free)
    out = []
    for tick,flag in enumerate(mask,w.start):
        if flag=='1':
            out.append('L')
        elif tick>=w.clear_from:
            out.append('C')
        elif tick==w.clear_from-1:
            out.append('U')
        else:
            free -= 1
            out.append('C' if (code>>free)&1 else 'U')
    assert free==0
    return ''.join(out)
