"""Rebuild the two-penalty summary from unrounded group contributions."""
from pathlib import Path
from decimal import Decimal as D
HERE=Path(__file__).resolve().parent
assert __debug__
rows=[s.split() for s in (HERE/'reader-frost-support.txt').read_text().splitlines()]
text=(HERE/'ReaderFrostSupport.md').read_text()
assert len(rows)==16
for i,r in enumerate(rows[1:8]):
    assert int(r[1])==143 and int(r[2])+int(r[3])==185
    assert int(r[2])==(60 if i==3 else 59)
    assert 1<=int(r[4])<=3
assert rows[4][0]=='main_early'
for token in ['143 had zero','other 185','in 59 histories','60 such histories','one to three',
              '0–25','10⁹','divide by all 164 pairs','16 sites','cannot isolate']:
    assert token in text
for label,r in zip(('Both uncovered','All active inputs in range','At least one below range'),rows[9:12],strict=True):
    a,b,c,d=[D(v)*10**9 for v in r[2:]]
    cells=' | '.join(f'{v:.3f}' for v in [a,c,b,d])
    assert f'| {label} | {r[1]} | {cells} |' in text
    if r[0]!='closed':
        assert c>a and d>b
assert sum(int(r[1]) for r in rows[9:12])==164
