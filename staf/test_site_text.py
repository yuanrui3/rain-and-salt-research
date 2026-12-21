"""Check the report against the recorded aggregate, with no source data."""
from pathlib import Path

here = Path(__file__).resolve().parent
rows = (here/'site.txt').read_text().splitlines()
text = (here/'SiteResults.md').read_text()
assert rows[0] == 'Affinely independent quartets 15/15'
assert 'All 15 four-point sets were affinely independent' in text
assert rows[1] == 'relative_radius six_lamp_test safe_quartets'
labels = {'certified':'Certified','bracket':'Opposite signs'}
expected = []
for row,radius,key in zip(rows[2:],('0','0.01','0.05'),('certified','bracket','bracket'),strict=True):
    r,decision,count = row.split()
    assert (r,decision,count)==(radius,key,'15/15')
    expected.append(f'| {r} | {labels[key]} | {count} |')
assert [s for s in text.splitlines() if s.startswith('| 0')] == expected
assert 'primary uniform guarantee failed' in text and 'particular pair can still' in text
assert 'does not fetch or recompute' in text
print('PASS recorded geometry decisions and limits, no source replay')
