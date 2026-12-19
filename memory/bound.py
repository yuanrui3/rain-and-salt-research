"""Lower bounds on action-response error given only a quantized arrival state."""
from pathlib import Path
import json
import math
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'interaction'))
import contrast as prior

N = 512
DEPTHS = (0, 8, 12, 16, 'exact')


def arrivals(step):
    path = {2: 'finer.jsonl', 10: 'pairs.jsonl'}[step]
    output = []
    with (ROOT/path).open() as data:
        for night in range(N):
            pair = []
            for _ in range(2):
                row = json.loads(next(data))
                assert row[:2] == [night, 'train']
                a = row[4][0][0]
                assert math.isfinite(a) and 0 <= a <= 1
                pair.append(a)
            output.append(pair)
    return np.array(output, dtype=float)


def code(z, bits):
    if bits == 'exact':
        return z
    levels = 2**bits
    return np.minimum((z*levels).astype(int), levels-1)


def ratio(v, bits):
    p, q = float(v).as_integer_ratio()
    if bits == 'exact':
        return p, q
    return min((p << bits)//q, (1 << bits)-1)


def classify(z, bits):
    x, y = code(z, bits).T
    same = x == y
    check = [ratio(u, bits) == ratio(v, bits) for u, v in z]
    np.testing.assert_array_equal(same, check)
    assert all((u, 0) != (v, 1) for u, v in zip(x, y, strict=True))
    high = int(np.sum(same & (x == 2**bits-1))) if bits not in (0, 'exact') else '-'
    return same, high


def gap(values):
    # Axes are night, order, action, site, component.
    a, b = (values[:, :, 1]-values[:, :, 0]).transpose(1, 0, 2, 3)
    norm = lambda x: np.linalg.norm(x, axis=-1)
    shared = (a+b)/2
    half = norm(a-b)/2
    np.testing.assert_allclose((norm(a-shared)+norm(b-shared))/2, half, atol=1e-12, rtol=0)
    other = np.full_like(a, .125)
    assert np.all((norm(a-other)+norm(b-other))/2 >= half-1e-12)
    return half.mean(axis=1)


def check_sums(values):
    # Independently reconstruct every four-way difference with scalar summation.
    arms = values.reshape(N, 4, -1).transpose(0, 2, 1).reshape(-1, 4)
    signed = np.fromiter((math.fsum((b, -a, c, -d)) for a, b, c, d in arms),
                         dtype=float, count=len(arms))
    delta = prior.interaction(values)
    np.testing.assert_allclose(signed.reshape(delta.shape), delta, atol=1e-12, rtol=0)
    return delta


def scores(f):
    surf = prior.trial.pairs.surface(f, np.arange(N), 'reference', None)
    prior.audit(f, surf)
    scalar, vectors = check_sums(f), check_sums(surf)
    out = np.column_stack([gap(f[..., None, None]), gap(surf[..., 3:]), gap(surf[..., :3])])
    np.testing.assert_allclose(2*out, np.column_stack([abs(scalar), prior.error(vectors)]),
                               atol=1e-12, rtol=0)
    return scalar, out


def boundary_tests():
    for bits in DEPTHS[:-1]:
        n = 1 << bits
        edges = np.arange(n+1)/n
        np.testing.assert_array_equal(code(edges, bits), np.minimum(np.arange(n+1), n-1))
        np.testing.assert_array_equal(code(np.nextafter(edges[1:], 0), bits), np.arange(n))


def show(x):
    return ' '.join(f'{a:.10f}' for a in x)


def main():
    assert N == prior.N
    boundary_tests()
    prior.controls()
    f = prior.inputs()
    values, masks, delta = {}, {}, {}
    print('step bits same highest all_scalar all_rough all_normal conditional_scalar conditional_rough conditional_normal')
    for step in (2, 10):
        z = arrivals(step)
        delta[step], values[step] = scores(f[step])
        previous = np.ones(N, dtype=bool)
        upper = np.full(3, np.inf)
        for bits in DEPTHS:
            same, highest = classify(z, bits)
            masks[step, bits] = same
            assert np.all(~same | previous)
            if bits == 0:
                assert same.all()
            subset = values[step][same]
            bound = subset.sum(axis=0)/N
            assert np.all(bound <= upper + 1e-12)
            previous, upper = same, bound
            conditional = show(subset.mean(axis=0)) if len(subset) else 'NA NA NA'
            print(step, bits, len(subset), highest, show(bound), conditional)
    baseline = (ROOT/'interaction'/'results.txt').read_text().splitlines()
    expected = [float(baseline[2].split()[-3]), *map(float, baseline[4].split()[-2:])]
    np.testing.assert_allclose(values[2].mean(axis=0)*2, expected, atol=5.01e-9, rtol=0)
    print('bits both changed resolved joint_contribution_scalar rough normal')
    resolved = abs(delta[2]) > np.maximum(1e-12, abs(delta[2]-delta[10]))
    for bits in DEPTHS:
        x, y = masks[2, bits], masks[10, bits]
        both = x & y
        print(bits, int(both.sum()), int((x ^ y).sum()), int((both & resolved).sum()),
              show(values[2][both].sum(axis=0)/N))
    print('PASS paired forcing, scalar sums, material probes, midpoint, bins and order bit')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main()
