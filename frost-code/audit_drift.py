"""Independent check of every printed assignment and summary against the archive."""
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLACK = D('1e-12')
TIE = D('1e-9')


def sign(gap):
    return 'T' if abs(gap) <= TIE else 'HL'[int(gap < 0)]


def verify(lines):
    saved = (HERE.parent/'fold-choice'/'scores.txt').read_text().splitlines()
    reference = {}
    for line in saved[1:]:
        k, digest, name, a, b, difference, direction = line.split()
        if name.startswith('byte_'):
            reference[int(k), name[5:]] = digest, D(a), D(b), D(difference), direction
    assert len(reference) == 66
    stream = iter(lines)
    limits = list(map(D, next(stream).split()[1:]))
    signed = (HERE/'signed.txt').read_text().splitlines()[2].split()
    assert len(limits) == 2
    for expected, found in zip(signed[2:], limits, strict=True):
        assert abs(D(expected)+SLACK-found) < D('1e-13')
    assert next(stream).split()[-2:] == ['peak', 'certified']
    shifts = Counter()
    counts = {'rough': Counter(), 'normal': Counter()}
    cert = Counter()
    observed = set()
    for k in range(33):
        changes = []
        for j, name in enumerate(('rough', 'normal')):
            f = next(stream).split()
            assert len(f) == 13 and f[0] == str(k) and f[2] == name
            digest, m, b, gap, direction = reference[k, name]
            assert f[1] == digest and f[6] == direction
            observed.add(digest)
            old, new = (list(map(D, f[i:i+3])) for i in (3, 7))
            assert all(abs(x-y) <= SLACK for x, y in zip(old, (m, b, gap)))
            for triplet, label in ((old, f[6]), (new, f[10])):
                left, right, delta = triplet
                assert min(left, right) >= 0 and abs(right-left-delta) < SLACK
                assert sign(delta) == label
            assert 0 <= D(f[11]) <= limits[j]+SLACK
            assert abs(old[2]-new[2]) <= 4*limits[j]+SLACK
            proof = abs(gap) > 4*limits[j]+TIE
            assert f[12] == str(int(proof))
            cert[name] += int(proof)
            changes.append((direction, f[10]))
            if k:
                counts[name][direction+f[10]] += 1
        if k:
            shifts[sum(x != y for x, y in changes)] += 1
        else:
            primary = all(x != 'T' and x == y for x, y in changes)
    assert len(observed) == 33
    assert next(stream) == 'primary_preserved '+str(primary)
    for name, tally in counts.items():
        label, group, *records = next(stream).split()
        assert label == name and group == 'alternatives' and len(records) == 9
        assert dict(x.split('=') for x in records) == {
            i+j:str(tally[i+j]) for j in 'HTL' for i in 'HTL'}
        assert next(stream) == f'{name} certified_of_33 {cert[name]}'
    assert next(stream).split() == ['alternatives_neither_one_both']+[str(shifts[i]) for i in range(3)]
    assert next(stream, None) is None


def run():
    rows = (HERE/'drift.txt').read_text().splitlines()
    verify(rows)
    for i, j in [(2, 1), (3, 3), (12, 6), (60, 9), (67, 10), (32, 11), (35, 12), (-1, 2)]:
        fault = rows.copy()
        cells = fault[i].split()
        cells[j] = '1' if cells[j] != '1' else '0'
        fault[i] = ' '.join(cells)
        try:
            verify(fault)
        except AssertionError:
            continue
        raise AssertionError((i, j))
    print('PASS all 66 comparisons, transition counts, certificates and eight rejected edits')


if __name__ == '__main__':
    run()
