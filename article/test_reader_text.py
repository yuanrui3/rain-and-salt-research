"""Trace the reader notes to stored intervals, spatial records and pilot summary."""
from pathlib import Path
from decimal import Decimal as D

root=Path(__file__).resolve().parent
def text(name):
    return (root/name).read_text()
def table(*cells):
    return '| '+' | '.join(cells)+' |'
def read(name):
    return [s.split() for s in text(name).splitlines()]

assert __debug__
doc=text('ReaderPrecision.md')
stats=read('reader-digits.txt')
labels=['Thickness drift','Thickness contrast error','Roughness drift','Normal drift']
for label,row in zip(labels,(r for r in stats if r[0]!='witness'),strict=True):
    assert table(label,row[2],row[3] if row[3]!='na' else 'Not reported') in doc
for w in [stats[3],stats[5]]:
    assert table(*(f'{D(v)/10**10:.10f}' for v in w[2:4]),f'{D(w[4])/10:.1f}%') in doc
assert '16.5497407997% and 16.5497408002%' in doc
center=100*(D('0.00076980')/D('0.00066049')-1)
assert f'{center:.5f}%' in doc
doc=text('ReaderAction.md')
rows=read('reader-action.txt')
assert ['12','56','56','56','24'] in rows
assert ['10','110','73','73','41'] in rows
assert ['13','56','56','56','24'] in rows
for label,r in zip(('Film in mm','Roughness','Normal distance'),(q for q in rows if q[0]=='12' and len(q)==7),strict=True):
    assert table(label,*(f'{D(x):.8f}' if D(x) else '0' for x in r[2:6])) in doc
for t,row in zip(['10','12','13'],read('reader-sphere.txt')[1:4],strict=True):
    assert row[0]==t and f'{D(row[5]):.2%}' in doc
assert ['12','24']==read('reader-sphere.txt')[2][:2]
pilot=text('../contact/PilotResults.md')
for phrase in ('103 one-tick interruptions','1507','2700','No image was rendered'):
    assert phrase in pilot and phrase in doc
assert 'public reproduction suite does not regenerate this pilot' in pilot
paper=text('ShortPaper.md')
assert '](ReaderAction.md)' in paper and '](ReaderPrecision.md)' in paper
assert '0.000660494 and 0.000769804' in paper
assert 'no production' in paper.lower() or 'a production game' in paper.lower()
