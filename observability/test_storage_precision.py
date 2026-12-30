"""Synthetic transport test against the fixed pinhole preflight."""
from collections import Counter
from fractions import Fraction as Q
from struct import pack, unpack
from test_validate import anchor, packet
from validate import EPS, validate


def single(x):
    return unpack('>f', pack('>f', x))[0]


def split(x):
    h = single(x)
    return h + single(x-h)


def read(u, v, z, store):
    pair = packet()
    xyz = [(u-2048)*z/1024, (v-1024)*z/1024, z]
    for role in ('left','right'):
        frame = pair[role]
        frame['camera'].update(size=[4096,2160], intrinsics=[1024,1024,2048,1024])
        frame['anchors'] = [
            anchor('control',[0,0,2],[2048,1024],2),
            anchor('probe',xyz,[store(u),store(v)],store(z))]
    result = validate(pair)
    if result['status'] == 'invalid':
        assert result['reason'] == 'pixel mismatch' and 'eligible' not in result
        return 'invalid'
    assert result['status'] == 'usable'
    if result['eligible'] == ['control','probe']:
        return 'supported'
    assert result['eligible'] == ['control']
    for reason in ('occluded','depth_mismatch'):
        if result['visibility'].get(reason+' / '+reason) == 1:
            return reason
    raise AssertionError(result)


def sweep(pixel, k):
    step = Q(2)**(k-23)
    counts = Counter()
    for i in range(32):
        expected = 2**k + step*Q(i,32)
        x = float(expected)
        rounded = 2**k + step*int(i>16)
        assert Q(x) == expected and Q(single(x)) == rounded
        assert split(x) == x
        args = (x,1024,4) if pixel else (2048,1024,x)
        assert read(*args, float) == read(*args, split) == 'supported'
        error = rounded-expected
        reason = 'supported'
        if abs(error) > Q(EPS):
            reason = 'invalid' if pixel else ('occluded' if error < 0 else 'depth_mismatch')
        assert read(*args, single) == reason
        counts[reason] += 1
    return counts


def binary(x):
    # Exact nearest-even multiple in the normalized binade for these inputs.
    step = Q(1, 2**23)
    while x >= step*2**24:
        step *= 2
    while x < step*2**23:
        step /= 2
    y = round(x/step)*step
    assert Q(single(float(x))) == y
    return y


def encodings(z):
    near = Q(1,8)
    q = near/z
    n = 2**24-1
    a = round(n*q)
    b = n-round(n*(1-q))
    assert (a != b) == ((n*q).denominator == 2)
    if a != b:
        assert abs(a-b) == 1 and a%2 == 0
    return binary(z), near/binary(q), near/(1-binary(1-q)), near*n/a, near*n/b


def compare(z):
    names = []
    for j,d in enumerate(encodings(z)):
        delta = d-z
        reason = 'supported'
        if abs(delta) > Q(EPS):
            reason = 'occluded' if delta < 0 else 'depth_mismatch'
        assert read(2048,1024,float(z),lambda x: float(d) if x==z else x) == reason
        if z < (32,16,2,2,2)[j]:
            assert reason == 'supported'
        names.append(reason)
    return names


def storage():
    ties = []
    for phase in (0,11,16,31):
        for k in range(7):
            counts = [0]*5
            for i in range(128):
                z = 2**k*(1+Q(2*i+1,256)) + Q(phase,2**(28-k))
                names = compare(z)
                if names[3] != names[4]:
                    assert set(names[3:]) == {'occluded','depth_mismatch'}
                    ties.append(z)
                for j,label in enumerate(names):
                    counts[j] += int(label == 'supported')
            assert counts[3] == counts[4]
            if k == 5:
                assert counts == {0:[128,70,0,4,4],11:[0,64,1,0,0],
                                  16:[0,62,3,0,0],31:[128,66,1,0,0]}[phase]
    assert ties == [Q(v,4) for v in (273,315,357,455)]
    assert compare(Q(273,4))[3:] == ['occluded','depth_mismatch']


def check():
    storage()
    for pixel,limit in [(True,12),(False,7)]:
        for k in range(limit):
            counts = sweep(pixel,k)
            assert counts['supported'] == [32,32,32,32,32,17,9,5,3,1,1,1][k]
    d = 2.**-20
    assert read(2048+d,1024,4,single) == 'supported'
    assert read(2048,1024+d,4,single) == 'supported'
    assert read(2048+d,1024+d,4,single) == 'invalid'


if __name__ == '__main__':
    check()
    print('PASS axial depth and pixel serialization checks')
