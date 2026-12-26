"""Exercise a tie, a strict majority and two false reports on invented data."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from unittest.mock import patch
import sys
from types import SimpleNamespace
import horizon_score
from horizon_report_check import check, one_step
from horizon import counts

for n in range(1,6):
    for table in product(range(3),repeat=n+1):
        assert one_step(table)==counts(table,[1])[1]

for hits in (8,9):
    pairs = [(1,3)]*hits+[(2,4)]*(16-hits)
    records = {(m,b):pairs for m in ('neural','analytic','base') for b in (8,12)}
    fake = SimpleNamespace(decode=lambda mode: pairs)
    stream = StringIO()
    with patch.dict(sys.modules,material_bound=fake), patch.object(
            horizon_score,'milestones',side_effect=lambda row,bits:row),redirect_stdout(stream):
        horizon_score.report()
    report = stream.getvalue()
    check(report,records)
    for bad in (report.replace('criterion','decision'),report.replace('| neural | 8 |','| neural | 7 |')):
        try:
            check(bad,records)
        except AssertionError:
            continue
        raise AssertionError('Invalid report accepted')
print('Invented one-step counts, decision boundary and altered report tests passed.')

from pathlib import Path
root = Path(__file__).resolve().parent
paper = (root.parent/'PAPER.md').read_text()
summary = (root/'HorizonResults.md').read_text()
assert '| neural | 8 | 6 | 1 / 3.5 / 46 | 19 / 31.0 / 101 |' in summary
assert '| analytic | 8 | 6 |' in summary
assert '[6 of 16 eight-bit neural sites](contact/HorizonResults.md)' in paper
assert 'below the planned minimum of nine' in paper
assert 'median of 3.5 steps' in paper
