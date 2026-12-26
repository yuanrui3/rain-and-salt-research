"""Measure only layouts that reconstruct the original serialized records."""
from pathlib import Path
import sys
from ordered import encode,decode,independent

sys.path.append(str(Path(__file__).resolve().parents[1]/'grid-cover'))
from storage_check import read,serialize


def checked(words,width):
    count = len(words)
    low = width-(count-1).bit_length()
    expected = (count*(low+1)+2**(width-low)-1+7)//8
    raw = encode(words,width)
    assert len(raw)==expected
    recovered = decode(raw,count,width)
    assert words==recovered==list(independent(raw,count,width))
    assert encode(recovered,width)==raw
    return recovered,len(raw)


def compare(records,width):
    m = (1<<width)-1
    raw = serialize(records,width)
    ends,centers = read(raw,width)
    assert list(zip(ends,centers,strict=True))==records
    stats = {'Raw':len(raw)}
    def ordered(xs):
        return all(x<=y for x,y in zip(xs,xs[1:]))
    def verify(e,c):
        table = list(zip(e,c,strict=True))
        assert table==records and serialize(table,width)==raw
    if len(records)<2:
        raise ValueError('Need an explicit internal endpoint')
    stats['Columns'] = None
    if ordered(ends[:-1]) and ordered(centers):
        e,s = checked(ends[:-1],width)
        c,t = checked(centers,width)
        verify(e+[m],c)
        stats['Columns'] = s+t
    stream = [x for pair in zip(centers,ends,strict=True) for x in pair][:-1]
    stats['Interleaved'] = None
    if ordered(stream):
        words,size = checked(stream,width)
        verify(words[1::2]+[m],words[::2])
        stats['Interleaved'] = size
    return stats
