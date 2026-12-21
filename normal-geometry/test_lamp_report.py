"""Audit the table, manuscript and signed decisions."""
from pathlib import Path
from lamp_table import table

here = Path(__file__).resolve().parent
lines = (here/'lamp.txt').read_text().splitlines()
expected, negatives = table(lines)
report = (here/'LampResults.md').read_text()
paper = here.parent/'PAPER.md'
if not paper.exists():
    paper = here.parent/'Manuscript.md'
assert negatives == 0 and 'No negative roundoff values' in report
assert expected == [s for s in report.splitlines() if s.startswith(('| Eight-bit', '| Continuous'))]
assert '58.53 to 69.08 millionths' in report and '58.53 to 69.08 millionths' in paper.read_text()
assert expected[-1].endswith('| decrease |')
for i in range(3, 25, 3):
    changed = lines.copy()
    changed[i] = changed[i].rsplit(' ', 1)[0]+' tie'
    try:
        table(changed)
    except AssertionError:
        continue
    raise AssertionError('missed a changed decision')
print('PASS table, manuscript and eight altered decisions')
