"""A two-site construction with no half steps. No stamp data or fitting."""
from math import sin, cos, sqrt
from struct import unpack_from
import numpy as np
from visit_stream import encode, decode, MODES
from visit_audit import replay


def surface(a,b):
    value = np.tile([0.,0.,1.],(221,1))
    for i,angle in enumerate((a,b)):
        value[208+i] = (-sin(angle),0,cos(angle))
    return value


def read_border(stream):
    assert len(stream)==956
    for i in range(4):
        start = i*239
        assert stream[start]==1
        peak,digit = unpack_from('<fB',stream,start+215)
        yield peak,digit%16-7,digit//16-7


def check(h,b):
    a = 7*h
    pole = surface(0,0)
    chord = 2*sin(b/2)/sqrt(221)
    for mode in MODES:
        control = [pole]*4
        data,base = encode(control,mode)
        np.testing.assert_array_equal(replay(data,control,mode),base)
        np.testing.assert_array_equal(base,control)
        assert len(data)==(4 if mode=='Clear' else 956)
        changes = []
        for early in (True,False):
            middle = surface(a if early else -a,0)
            source = [pole,middle,surface(a,b),pole]
            raw,shown = encode(source,mode)
            np.testing.assert_array_equal(decode(raw),shown)
            np.testing.assert_allclose(replay(raw,source,mode),shown,atol=2e-14,rtol=0)
            assert len(raw)==(480 if mode=='Clear' else 956)
            if mode=='Commit':
                expected = [(0,0,0),(a,7 if early else -7,0),
                            (b,0,7) if early else (2*a,7,0),(a,-7,0)]
                assert list(read_border(raw))==expected
            keep = early and mode in ('Commit','Clear')
            ghost = early and mode=='Commit'
            expected = [pole,middle,surface(a,b if keep else 0),
                        surface(0,b if ghost else 0)]
            np.testing.assert_allclose(shown,expected,rtol=0,atol=2e-15)
            changes.append(shown-base)
        gap = np.linalg.norm(changes[1]-changes[0],axis=(1,2))/sqrt(221)
        np.testing.assert_allclose(gap[[0,2,3]],[
            0,chord if mode in ('Commit','Clear') else 0,
            chord if mode=='Commit' else 0],rtol=0,atol=2e-15)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for h in (1/64,1/32,1/16):
        for k in (1,2,3):
            check(h,k*h/8)
    print('PASS two-site chord, byte peaks, digits and four rules at nine settings')
