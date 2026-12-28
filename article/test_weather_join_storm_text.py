"""Check narrative thresholds and the explicit seven swaps."""
from pathlib import Path
root=Path(__file__).resolve().parent
def doc(suffix):
    return (root/('WeatherJoin'+suffix+'.md')).read_text()
def rows(suffix):
    return [s.split() for s in (root/('weather-join-'+suffix+'.txt')).read_text().splitlines()]
def pct(v):
    return f'{abs(float(v)):.3f}%'
storm=rows('storm')[1:]
for field,name in [('rough','Roughness'),('normal','Normal vector')]:
    low,high=[f'{float(r[9]):+.3f}%'.replace('-','−') for r in storm if r[0]==field and r[1].startswith('ratio')]
    assert f'| {name} | {low} | {high} |' in doc('Storm')
assert all(r[2]==('12' if r[1].startswith('gap') else '23') for r in storm)
for r in rows('exceptions'):
    if r[0]=='drift':
        assert pct(r[-1]) in doc('Exceptions')
    if r[:2]==['identity','3']:
        assert r[-1]=='12,31,95' and '12, 31 and 95' in doc('Exceptions')
links=rows('links')
assert links[1][-2:]==['14','14']
for h,order in enumerate(links[4][2].split('.')):
    p=list(range(16))
    if h in (12,15,31,95):
        p[9],p[14]=14,9
    if h in (12,31,95):
        p[11],p[12]=12,11
    assert [int(z,16) for z in order]==p
assert '14 of 2,624 links' in doc('Links')
for which in ('Links','Budget'):
    for row in rows(which.lower())[-2:]:
        assert pct(row[-1]) in doc(which)
assert rows('budget')[-3]==['summary','10','15','16','12,31,95']
assert '15 and 16' in doc('Budget')
for r in rows('close')[1:-1]:
    assert '| '+' | '.join([r[0],r[1],r[3].replace(',',', ')])+' |' in doc('Close')
assert '16 links on three storms' in doc('Close')
