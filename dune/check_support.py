"""Recount the support report against the earlier public bounds without measurements."""
from fractions import Fraction as F
from pathlib import Path
import sys

from summary import parse

CUTS = (F(1,200), F(1,100), F(1,50))
GRIDS = (64,32,128)


def verify(reference, text):
    groups = parse(reference)
    labels = {k: label for label, group in groups.items() for k in group}
    rows = iter(text.splitlines())
    assert next(rows) == 'test coverage bins cutoff supported conflicts minimum_deletions surviving status'
    table = {(label,n,q): [] for label in groups for n in GRIDS for q in CUTS}
    for j in range(1,30):
        name = f'T{j:02}'
        if j in (5,26):
            assert next(rows).split() == [name, 'missing_line3' if j == 5 else 'missing']
            continue
        label = labels[name]
        _, kept, baseline = groups[label][name]
        for n in GRIDS:
            prior = None
            old = baseline[n]
            for q in CUTS:
                fields = next(rows).split()
                assert fields[:4] == [name, label, str(n), str(q)] and len(fields) == 9
                support, conflicts, cost, left = map(int, fields[4:8])
                assert support == old.supported and 0 <= conflicts <= old.positive
                assert (old.maximum > q) == (conflicts > 0) == (cost > 0)
                assert left == support-conflicts
                # Each surviving supported bin needs at least one observation per row.
                # Within each conflict the cheapest group costs at most any other group.
                assert conflicts <= cost <= min(kept)-left
                assert fields[8] == ('unavailable' if left == 0 else
                                     'unchanged' if conflicts == 0 else 'reduced')
                if prior is not None:
                    extra, price = prior[0]-conflicts, prior[1]-cost
                    assert 0 <= extra <= price and (extra == 0) == (price == 0)
                prior = (conflicts, cost)
                table[label,n,q].append((cost,left))
    assert next(rows,None) is None
    output = ['coverage bins cutoff runs no_original_conflict one_record multiple_records no_support_left']
    for (label,n,q), values in table.items():
        assert len(values) == len(groups[label])
        costs, left = zip(*values)
        row = (label, n, q, len(costs), costs.count(0), costs.count(1),
               sum(x > 1 for x in costs), left.count(0))
        output.append(' '.join(map(str, row)))
    return '\n'.join(output)


if __name__ == '__main__':
    if not __debug__ or sys.argv[1:] != ['--report']:
        raise SystemExit('Enable assertions and supply --report with derived text on stdin.')
    print(verify(Path(__file__).with_name('bounds.txt').read_text(encoding='ascii'), sys.stdin.read()))
