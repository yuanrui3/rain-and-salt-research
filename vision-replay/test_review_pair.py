"""Manufactured paired reviews only. No real imagery or log reader."""
from dataclasses import replace
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_pair import Review, combine, inventory
from test_label_join import SOURCE, trial, reject


def check():
    if not __debug__:
        raise RuntimeError('verification requires assertions')
    zero = (0, 0)
    base = Review(zero, zero, zero)
    for field in ('glass', 'glare', 'blade'):
        for bits in product((0, 1, None), repeat=4):
            a, b = [replace(base, **{field: pair}) for pair in (bits[:2], bits[2:])]
            r = combine(a, b)
            assert r == combine(b, a)
            if field == 'glass':
                expected = 0 if bits.count(0) == 4 else 1 if bits.count(1) == 4 else None
                assert r.glass == expected and r.glare == zero
                conflicts = [(i, j) for i, x in enumerate(bits) for j, y in enumerate(bits)
                             if x == 0 and y == 1]
                assert ('glass_mixed_views' in r.flags) == any(i//2 == j//2 for i, j in conflicts)
                indirect = len(conflicts) == 1 and all(i//2 != j//2 and i%2 != j%2 for i, j in conflicts)
                assert ('glass_cross_review_views' in r.flags) == indirect
                assert ('glass_disagreement' in r.flags) == any(abs(i-j) == 2 for i, j in conflicts)
                assert ('glass_unknown' in r.flags) == (None in bits)
            elif field == 'blade':
                assert r.glass == (0 if bits.count(0) == 4 else None)
                assert ('blade_overlap' in r.flags) == (1 in bits)
            else:
                assert r.glass == 0
                for i, v in enumerate(r.glare):
                    col = bits[i::2]
                    assert v == (0 if col == (0, 0) else 1 if col == (1, 1) else None)
    keys, labels = trial(0, 54)
    images = tuple(im for im, _ in labels)
    glare = replace(base, glare=(0, 1))
    both = replace(glare, glass=(1, 1))
    blade = replace(base, blade=(0, 1))
    wet = replace(base, glass=(1, 1))
    first = tuple(zip(images, (base, glare, both, blade, base)))
    second = tuple(zip(images, (base, glare, both, wet, wet)))
    def run(rows):
        return inventory(SOURCE, keys, rows, second)
    found = run(first)
    assert found == inventory(SOURCE, keys, reversed(second), reversed(first))
    assert tuple(k for k, _ in found) == keys
    assert [r.group() for _, r in found] == ['clean', 'glare', 'both', 'unresolved', 'unresolved']
    assert set(found[3][1].flags) == {'blade_overlap', 'blade_disagreement', 'glass_disagreement'}
    assert found[4][1].flags == ('glass_disagreement',)
    for changes in ({'source':'other'}, {'main':99}, {'wide_end':images[0].wide_end+1}):
        reject(run, ((replace(images[0], **changes), base),) + first[1:])
    reject(run, first[:-1])
    reject(run, first + first[:1])
    for bad in ((True, 0), (0., 1), (1,), [0, 0], (0, 2)):
        reject(combine, base, replace(base, glare=bad))
    changed = (replace(keys[0], status='missing', image=None),
               replace(keys[1], status='short_history'), *keys[2:])
    alt = inventory(SOURCE, changed, first[1:], second[1:])
    assert len(alt) == 5 and alt[0][1].group() == 'unresolved'
    assert alt[0][1].flags == ('unavailable',) and alt[1][0].status == 'short_history'
    assert alt[1][1] == found[1][1]
    print('PASS 243 one-field assignments, mixed five-image roster and receipt checks')


if __name__ == '__main__':
    check()
