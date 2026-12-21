"""Invented controls for exact source reproduction. No stamp inputs."""
import struct
import numpy as np
from edge_code import encode, decode
from test_edge_code import read
from check_writer import blocks, write


def agree(field):
    enc = {}
    ref = blocks(field)
    for name in ('Direct','Cosine','Split'):
        enc[name] = raw = encode(name,field)
        assert len(raw)==214
        assert raw == b''.join(write(part,4) for part in ref[name])
        if name=='Direct':
            np.testing.assert_allclose(read(raw,name), decode(name,raw),atol=1e-15,rtol=0)
    return enc


def two_sites():
    from fractions import Fraction as Q
    basis = ((Q(4,5), Q(3,5)), (-Q(3,5),Q(4,5)))
    def dot(x,y):
        return sum(a*b for a,b in zip(x,y))
    assert dot(*basis)==0 and all(dot(v,v)==1 for v in basis)
    original = (Q(11,12),Q(9,12))
    for x,loss in ((original,13),(original[::-1],37)):
        a = tuple(map(round,x))
        coefficients = tuple(round(dot(x,v)) for v in basis)
        assert a==(1,1) and coefficients==(1,0)
        b = tuple(dot(coefficients,row) for row in zip(*basis))
        def squared(z):
            return sum((i-j)**2 for i,j in zip(x,z))
        assert (squared(a),squared(b))==(Q(25,360),Q(loss,360))
        assert abs(squared(a)-squared(b))==Q(1,30)
    print('PASS exact two-site rotation and reversed ranking')


def test():
    two_sites()
    field = np.zeros(412)
    field[0] = 1
    field[2:4] = (.01,.02)
    changed = field.copy()
    changed[2:4] = field[3:1:-1]
    a,b = agree(field),agree(changed)
    assert not np.array_equal(field,changed)
    assert a['Direct']==b['Direct']
    assert read(a['Direct'],'Direct')[2:4].tolist()==[0.,0.]
    altered = changed.copy()
    altered[2] = .2
    c = agree(altered)
    assert c['Direct'][:4]==a['Direct'][:4] and c['Direct'][4:]!=a['Direct'][4:]
    # Increasing just the peak changes the header while every integer code stays put.
    d = agree(changed*2)
    assert struct.unpack('<f',d['Direct'][:4])==(2.,)
    assert d['Direct'][4:] == a['Direct'][4:]
    zeros = agree(np.zeros(412))
    assert all(not read(raw,name).any() for name,raw in zeros.items())
    print('PASS exact writers, unchanged bytes after a swap, peak-only and coefficient-only changes')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    test()
