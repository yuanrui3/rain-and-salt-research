"""Manufactured camera sources with colliding local keys. No recorded data."""
from dataclasses import replace
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from component import Segment, compare
from review_pair import Review
from label_join import Capture
from support import Key, Image, Schedule

S = 10**9


def segment(group, source, n):
    keys = []
    for i in range(n):
        t = (5+i)*S
        v = Image(i, i+21, i+103, t-4000000, t, t-4000000, t, t+20000000)
        keys.append(Key('same', t, 'ready', v))
    return Segment(group, source, Schedule('same', 5*S, n), tuple(keys))


SEAL = (segment('a', 'north', 1), segment('b', 'south', 3))


def inputs(labels, seal=SEAL):
    first, second, a, b = [], [], [], []
    items = iter(labels)
    for block in seal:
        for k in block.keys:
            y = next(items)
            v = k.image
            if v is not None:
                im = Capture(block.source, k.segment, v.main, v.wide,
                             v.main_start, v.main_end, v.wide_start, v.wide_end)
                vote = Review((y or 0, y or 0), (0, 0), (0, 0))
                first.append((im, vote))
                second.append((im, replace(vote, blade=(0, 1)) if y is None else vote))
            p, q = (0, 1) if block.source == 'north' else (F(3, 4), F(1, 4))
            row = (block.component, block.source, k)
            a.append((*row, p if k.status == 'ready' else None))
            b.append((*row, q if k.status == 'ready' else None))
    return first, second, a, b


def exhaustive():
    assert SEAL[0].keys[0] == SEAL[1].keys[0]
    for labels in product((0, 1, None), repeat=4):
        x, y, a, b = inputs(labels)
        coverage, known, lo, hi = compare(SEAL, x, y, a, b)
        # Explicit loss tables A minus B for a clear or obstructed image.
        choices = [(0, 1) if s is None else (s,) for s in labels]
        values = [F(2*i-1, 2) + F(3-2*(j+k+m), 12)
                  for i, j, k, m in product(*choices)]
        n = int(labels[0] is not None)
        south = [1-2*j for j in labels[1:] if j is not None]
        assert coverage == {'a': (1, 1, n), 'b': (3, 3, len(south))}
        assert (lo, hi) == (min(values), max(values))
        assert hi-lo == 1-n + F(3-len(south), 6)
        point = None if not n or not south else F(2*labels[0]-1, 2)+F(sum(south), 4*len(south))
        assert known == point
        assert compare(SEAL[::-1], y[::-1], x[::-1], b[::-1], a[::-1]) == (
            coverage, None if known is None else -known, -hi, -lo)
    assert compare(SEAL, *inputs((1, 0, 0, 0)))[1] == F(3, 4)
    assert compare(SEAL, *inputs((0, 0, 0, 0)))[1] == -F(1, 4)
    assert compare(SEAL, *inputs((None,)*4))[1:] == (None, -F(3, 4), F(3, 4))


def refused(roster, *rows):
    try:
        compare(roster, *rows)
    except ValueError:
        return
    raise AssertionError('accepted mismatched records')


def controls():
    labels = (0,)*4
    x, y, a, b = inputs(labels)
    head, tail = SEAL
    pooled = (head, replace(tail, component='a'))
    assert compare(pooled, *inputs(labels, pooled))[1] == F(1, 8)
    refused(SEAL, *inputs(labels, pooled))
    refused(SEAL, x[1:], y[1:], a[1:], b[1:])
    refused(SEAL, x, y, a[1:], b[1:])
    refused(SEAL, x, y, a[1:2]+a[1:], b)
    refused(SEAL, [x[1], *x[1:]], y, a, b)
    refused(SEAL, x, y, a+a[:1], b)
    refused(SEAL, x, y, [(*a[0][:2], replace(a[0][2], status='short_history'), None), *a[1:]], b)
    im, vote = x[0]
    for diff in ({'wide':999}, {'source':'other'}, {'main_start':im.main_start-1}):
        refused(SEAL, [(replace(im, **diff), vote), *x[1:]], y, a, b)
    glare = [(im, replace(vote, glare=(1, 0))), *x[1:]]
    assert compare(SEAL, glare, y, a, b) == compare(SEAL, x, y, a, b)
    absent = replace(head.keys[0], status='missing', image=None)
    short = replace(head.keys[0], status='short_history')
    for key in (absent, short):
        blocked = (replace(head, keys=(key,)), tail)
        assert compare(blocked, *inputs(labels, blocked)) == (
            {'a': (1, 0, 0), 'b': (3, 3, 3)}, None, None, None)
        alone = blocked[:1]
        assert compare(alone, *inputs(labels, alone)) == (
            {'a': (1, 0, 0)}, None, None, None)
    # Names cannot legitimize reuse of a source clock or one camera exposure.
    other = replace(head, schedule=Schedule('later', 6*S, 1),
                    keys=(replace(tail.keys[1], segment='later'),))
    multi = (head, other)
    assert compare(multi, *inputs(labels, multi))[0] == {'a': (2, 2, 2)}
    split = (head, replace(other, component='b'))
    refused(split, *inputs(labels, split))
    v = head.keys[0].image
    # Artificial long main exposure to isolate a repeated wide exposure
    # without failing the per-key start-skew or slot tests.
    again = replace(other.keys[0].image, main_start=v.main_start,
                    wide_start=v.wide_start, wide_end=v.wide_end)
    altered = replace(other.keys[0], image=again)
    altered.validate()
    reused = (head, replace(other, keys=(altered,)))
    refused(reused, *inputs(labels, reused))
    overlap = (head, replace(other, keys=(replace(absent, segment='later', tick=5*S+1),),
                             schedule=Schedule('later', 5*S+1, 1)))
    refused(overlap, *inputs(labels, overlap))
    refused(SEAL, x, y, [(*a[0][:3], True), *a[1:]], b)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('verification requires assertions')
    exhaustive()
    controls()
    print('PASS 81 shared-label designs, coverage, width, source identity and component controls')
