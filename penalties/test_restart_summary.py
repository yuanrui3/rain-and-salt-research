"""Check the save and restart summary against independently tested records."""
from pathlib import Path
here = Path(__file__).resolve().parent
article = (here.parent/'article/SkipRecords.md').read_text()


def rows(name):
    return [line.split() for line in (here/('patch-'+name+'.txt')).read_text().splitlines()]


returns = rows('return')
assert len(returns)==10
for idx in (0,2):
    assert returns[idx][2:]=='0 - - - 0 0 0 0 0 0'.split()
    assert returns[idx+5][2:]=='13 2 12.0 19 12 3 30 3 7 3'.split()
assert 'all 13 separated within 19 minutes' in article and 'by 15 levels' in article
witness = rows('witness')
for i in (2,4):
    assert witness[i][2]=='88' and witness[i][-2:]==['64','98']
    assert witness[i-1][-2]=='17'
assert '64 and 98 at minute 88' in article and 'by 17 levels' in article
bits = rows('bits')
restart = rows('restart')
assert len(bits)==len(restart)==6
for a,b in zip(bits,restart,strict=True):
    assert a[0]==b[0] and int(a[3])<=int(b[3]) and b[-1]=='0'
assert bits[0][4]==restart[0][4]=='13'
assert bits[1][3:5]==['20','5'] and restart[1][3:5]==['29','5']
assert restart[1][5:7]==['19','8']
assert '13 additional bits' in article and '20 to 29' in article and 'eight families' in article
