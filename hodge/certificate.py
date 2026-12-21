"""Check the endpoints on the finite replay directions and stored Direct bitstreams."""
from fractions import Fraction as F
from math import floor, ceil, isqrt
import struct
import numpy as np
from normal_bound import EPS, M, V, Z
from report import HERE, parse
from test_trace import fields
from trace import inputs
import edge_code as ec

P = 10**18
Q = 10**30


def direction(n):
    x, y, z = map(lambda t: F.from_float(float(t)), n)
    assert z > 0
    return -x/z, -y/z


def certify_floor(e, proposal, s):
    # Obtain a convenient witness numerically. Only the integer vector is trusted.
    d, b = ec.operators()
    w = b.astype(np.int64) @ np.rint(proposal*2**40).astype(np.int64)
    w = list(map(int, w))
    # Each vertex sees at most four edges with unit coefficients.
    assert max(map(abs,w)) < 2**55
    assert not (d.astype(np.int64).T @ np.array(w, dtype=np.int64)).any()
    if not any(w):
        assert s == 0
        return
    lower = sum(k*(floor(p*P) if k >= 0 else ceil(p*P)) for p,k in zip(e,w,strict=True))
    assert lower > 0
    assert lower**2 >= M * P**2 * sum(k*k for k in w) * s**2


def direct(raw):
    assert len(raw) == 214
    for block in (raw[:108], raw[108:]):
        peak = F.from_float(struct.unpack_from('<f', block)[0])
        assert peak >= 0
        for octet in block[4:]:
            for digit in (octet % 16, octet // 16):
                assert digit < 15
                yield (digit-7)*peak/7


def chord_upper(p, q):
    # Return an integer upper bound on Q times squared chord length.
    x, y = p
    a, b = q
    num = 1+x*a+y*b
    assert num > 0
    sq = num**2/((1+x*x+y*y)*(1+a*a+b*b))
    assert 0 < sq <= 1
    return 2*(Q-isqrt((sq.numerator*Q**2)//sq.denominator))


def validate(source, incoming, solver, row):
    off, on = [[direction(n) for n in branch] for branch in source]
    assert all((1+x*x+y*y)*Z**2 <= 1 for x,y in on)
    v, _ = fields(source, incoming)
    packet = iter(direct(ec.encode('Direct', v)))
    decoded = [list(pair) for pair in off]
    e = []
    for axis in range(2):
        for k in range(221):
            edge = divmod(k, 13)[axis]
            if edge == (0 if incoming else (16,12)[axis]):
                assert off[k][axis] == on[k][axis]
                continue
            e.append(on[k][axis]-off[k][axis])
            decoded[k][axis] += next(packet)
    assert next(packet, None) is None and len(e) == M
    s = max(F(0), F(row['Limit'][0])-EPS)
    certify_floor(e, solver @ v, s)
    upper = F(row['Direct'][1])+EPS
    total = sum(chord_upper(p,q) for p,q in zip(on, decoded, strict=True))
    assert total <= V*Q*upper**2


def main():
    scores = parse((HERE/'scores.txt').read_text())
    b = ec.operators()[1]
    solver = np.linalg.solve(b.T @ b, b.T)
    checked = set()
    for t, mat, source in inputs():
        for incoming in (False, True):
            key = (t,mat,'in' if incoming else 'out')
            validate(source, incoming, solver, scores[key][1])
            checked.add(key)
    assert checked == scores.keys()
    print('PASS integer witnesses and Direct chord bounds on all 54 finite inputs')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
