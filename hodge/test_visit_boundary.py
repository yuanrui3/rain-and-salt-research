"""Test the vertical-target diagnostic on invented records only."""
from fractions import Fraction
from struct import pack
import numpy as np
from visit_boundary import parts, boundaries
from test_visit_stream import toy, K, MODES, encode, decode, replay, reject


def change(raw, index, byte):
    return raw[:index]+bytes([byte])+raw[index+1:]


def block(peak, digit):
    return pack('<f',peak)+bytes([119+digit])+b'\x77'*109+(
        pack('<f',0)+b'\x77'*96+pack('<f',0)+b'\x77'*6+b'\x07'+
        pack('<f',0)+b'\x77'*8+b'\x07')


def run():
    for sign in (-1,1):
        previous = [block(1,-sign),block(3,-2*sign)]
        a,b = block(2,3*sign),block(2,4*sign)
        for u in (a,b):
            for v in (a,b):
                assert boundaries(previous,u,v)==[
                    (0,0,Fraction(7*sign,2),u[4]-119,v[4]-119)]
        reject(boundaries,previous,a,block(2,5*sign))
        reject(boundaries,previous,a,block(3,4*sign))
        reject(boundaries,previous[:-1],a,b)
        reject(boundaries,previous,block(0,0),block(0,0))
        reject(parts,change(a,237,23))
        reject(parts,change(a,5,255))
        reject(parts,block(0,1))
        reject(parts,b[:-1])
    # This fixture first exposed two floating choices at an exact tie.
    # The direction of rounding can vary between linear algebra libraries.
    for mode in MODES:
        for middle in (9,10):
            source = (toy(12),toy(middle),toy(6),np.tile(K,(221,1)))
            data,shown = encode(source,mode)
            ties = []
            reference = replay(data,source,mode,terminal_report=ties)
            np.testing.assert_array_equal(shown,decode(data))
            np.testing.assert_allclose(reference,shown,rtol=0,atol=2e-14)
            if mode=='Commit' and middle==9:
                assert len(ties)==1 and ties[0][:3]==(0,175,Fraction(7,2))
                assert [parts(data[j+1:j+239])[0][1][175] for j in (0,239,478)]==[0,-1,-2]
                # Force the alternate writer choice in the recorded example.
                raw = data[-238:]
                assert raw[91] in (165,181)
                alternate = change(raw,91,346-raw[91])
                prefix = [data[j+1:j+239] for j in (0,239,478)]
                witness, = boundaries(prefix,raw,alternate)
                assert set(witness[-2:])=={3,4}
                try:
                    replay(data[:-238]+alternate,source,mode,terminal_report=[])
                except ValueError as exc:
                    assert str(exc)=='wrong terminal payload'
                else:
                    raise AssertionError('accepted tampered tie')
            if any(u!=v for k,i,x,u,v in ties):
                reject(replay,data,source,mode)
            else:
                replay(data,source,mode)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
    print('PASS rational half steps, strict failure, both signs and four modes')
