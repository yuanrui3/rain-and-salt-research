"""Check the transfer synthesis against the three archived measurements."""
from pathlib import Path
from decimal import Decimal

here = Path(__file__).resolve().parent
paper = (here.parent/'PAPER.md').read_text()
doc = (here/'TransferLight.md').read_text()


def rows(name):
    return iter(line.split() for line in (here/name).read_text().splitlines())


peaks = rows('transfer-light.txt')
timing = rows('transfer-timing.txt')
support = list(rows('transfer-support.txt'))
suffix = {s[2]: s for s in rows('patch-suffix.txt') if s[:2] == ['sweep', 'joint']}
radius = {s[2]: s for s in rows('patch-radius.txt') if s[:2] == ['sweep', 'joint']}
for mode, label in [('reference', 'Analytic'), ('neural', 'Learned')]:
    m, classes, split, positive = next(peaks)
    assert mode == m and split == positive
    assert suffix[m][3:7] == [classes, split, '2', '1']
    assert radius[m][3:7] == ['1', '1', '0', '0']
    tag, family, a, b, minute, centre, lamp, gap, half = next(peaks)
    assert (tag, family, lamp) == ('peak', '5', '0')
    v, w = next(peaks), next(peaks)
    assert v[1:4] == w[1:4] and int(w[4])-int(v[4]) == 1
    assert abs(Decimal(v[5])-Decimal(w[5])-Decimal(gap)) <= Decimal('2e-10')
    assert f'| {label} | {split} / {int(classes):,} | {Decimal(gap):.6f} | {Decimal(half):.6f} | {minute} | {centre} |' in doc
    cases = int(split)*152
    assert next(timing) == [m, classes, split, str(cases)]
    same, forward, reverse = next(timing), next(timing), next(timing)
    assert next(timing)[0] == 'forward_minus_reverse'
    by_class = [s for s in support if s[0] == m]
    assert len(by_class) == int(split)
    assert all(r[5:7] == ['33', '1'] and r[9:] == ['0']*3 for r in by_class)
    assert sum(int(r[7]) for r in by_class) == int(forward[1]) == int(reverse[1])
    assert sum(int(r[8]) for r in by_class) == int(same[1])
    assert f'| {label} | {cases:,} | {same[1]} | {forward[1]} | {reverse[1]} |' in doc
    if mode == 'reference':
        for phrase in (f'{int(classes):,} analytic identities', f'{split} each mapped',
                       f'Across {cases:,} combinations', f'in {same[1]} cases',
                       f'same {forward[1]} cases', f'gap was {Decimal(gap):.6f}'):
            assert phrase in paper
        assert all(f'{Decimal(s[5]):.5f}' in doc for s in (v, w))
assert next(peaks, None) is None and next(timing, None) is None
