"""Verify the action bounds from decimal exports and scalar material equations."""
from decimal import Decimal as D, localcontext
from pathlib import Path
import json
import math
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'interaction'))
from contrast import reference


def records(path):
    with path.open() as f:
        for i in range(512):
            a, b = [json.loads(next(f), parse_float=D) for _ in (0, 1)]
            assert a[:2] == b[:2] == [i, 'train']
            assert a[2] == b[2] and a[3][::-1][1:] == b[3][:2] and a[3][-1] == b[3][-1]
            yield a[4][0], b[4][0]


def mean(rows, denominator):
    if not denominator:
        return ['NA']*3
    return [math.fsum(col)/denominator for col in zip(*rows, strict=True)] if rows else [0.]*3


def close(values, tokens):
    for a, b in zip(values, tokens, strict=True):
        if a == 'NA':
            assert b == a
        else:
            assert abs(a-float(b)) <= 5.01e-11


def check():
    lines = iter((HERE/'results.txt').read_text().splitlines())
    next(lines)
    rng = np.random.default_rng(8261)
    uv = [[((x+rng.random())/8, (y+rng.random())/8)
           for x in range(8) for y in range(8)] for _ in range(4)]
    phases = [np.random.default_rng(i).uniform(0., 2*math.pi, 4) for i in range(100, 104)]
    sets, effects, scores = {}, {}, {}
    depths = (0, 8, 12, 16, 'exact')
    for step, name in [(2, 'finer.jsonl'), (10, 'pairs.jsonl')]:
        sets[step] = {k:set() for k in depths}
        high = {k:0 for k in depths[1:-1]}
        effects[step], scores[step] = [], []
        for i, ((x,a,b), (y,c,d)) in enumerate(records(HERE.parent/name)):
            for k in depths:
                if k == 'exact':
                    same = x == y
                else:
                    p, q = [min(int(v*(2**k)), 2**k-1) for v in (x, y)]
                    same = p == q
                    if k and same and p == 2**k-1:
                        high[k] += 1
                if same:
                    sets[step][k].add(i)
            effect = (b-d)-(a-c)
            effects[step].append(effect)
            rough, normal = [], []
            for point in uv[i%4]:
                r = [reference(point, float(z), phases[i%4]) for z in (a, b, c, d)]
                diff = [((v-x1)-(u-w))/2 for u,v,w,x1 in zip(*r, strict=True)]
                rough.append(abs(diff[3]))
                normal.append(math.hypot(*diff[:3]))
            scores[step].append((abs(float(effect))/2, math.fsum(rough)/64, math.fsum(normal)/64))
        for k in depths:
            row = next(lines).split()
            subset = [scores[step][i] for i in sets[step][k]]
            assert row[:4] == list(map(str, (step, k, len(subset), high.get(k, '-'))))
            close(mean(subset, 512), row[4:7])
            close(mean(subset, len(subset)), row[7:])
    next(lines)
    for k in depths:
        row = next(lines).split()
        common = sets[2][k] & sets[10][k]
        changes = sets[2][k] ^ sets[10][k]
        n = sum(abs(effects[2][i]) > max(D('1e-12'), abs(effects[2][i]-effects[10][i]))
                for i in common)
        assert row[:4] == list(map(str, (k, len(common), len(changes), n)))
        close(mean([scores[2][i] for i in common], 512), row[4:])
    print('PASS decimal input bins and interactions, 262144 scalar material evaluations')


if __name__ == '__main__':
    with localcontext() as ctx:
        ctx.prec = 65
        check()
