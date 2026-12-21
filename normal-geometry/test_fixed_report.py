"""Check every public table row and reject altered witness and proof records."""
from pathlib import Path
from fixed_table import table

here = Path(__file__).resolve().parent
records = (here/'fixed.txt').read_text().splitlines()
summary, examples = table(records)
text = (here/'FixedResults.md').read_text()
paper = here.parent/'PAPER.md'
if not paper.exists():
    paper = here.parent/'Manuscript.md'
assert [s for s in text.splitlines() if s.startswith(('| Eight-bit', '| Continuous'))] == summary+examples
assert all('positive | no' in s for s in summary[:3])
assert 'mixed | yes' in summary[-1]
assert 'within 45 degrees of vertical' in paper.read_text()
assert 'four initial quadrant tests' in text
assert all(s.endswith('8 / 8 |') for s in summary)
for start, bad in [('witness -1', 'witness -1 0 0'),
                   ('decision mixed', 'decision positive opposes_mean no'),
                   ('proof 0 1', 'proof 0 1 0 4'),
                   ('values 0', 'values 0 0 0 0')]:
    altered = records.copy()
    i = next(i for i, line in enumerate(records) if line.startswith(start))
    altered[i] = bad
    try:
        table(altered)
    except AssertionError:
        continue
    raise AssertionError('accepted altered '+start)
print('PASS lamp tables, proof effort and four altered records')
