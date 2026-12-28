"""Keep bracket counts, feasibility denominators and guarantees aligned."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter

root = Path(__file__).resolve().parent


def read(name):
    return (root/name).read_text()


decision = read('ContactSlewDecision.md')
records = read('contact-slew-decision.txt').splitlines()
thresholds = Counter(line.split()[4] for line in records[1:243] if line.endswith(' above'))
assert thresholds=={'0':1,'2/11':9,'6/11':9,'10/11':9}
assert 'Nine each are 2/11, 6/11 and 10/11' in decision
for row in records[244:]:
    g,s,n,*rest = row.split()
    label = 'Reset at 6' if g=='reset' else 'Continuous'
    speed = 'All six limits' if g=='reset' else {'0':'0','1/2':'0.5'}.get(s,'1, 2, 4 or 40')
    bracket = sum(map(int,rest[:-2]))
    assert f'| {label} | {speed} | {n} | {bracket} | {rest[-2]} | {rest[-1]} |' in decision
anchor = read('ContactSlewAnchor.md')
summary = [line.split() for line in read('contact-slew-anchor.txt').splitlines()[674:]]
for g,label in [('channel','Continuous'),('reset','Reset at 6')]:
    for a in ['0','1','2']:
        selected = [v for v in summary if v[0]==g and v[2]==a]
        assert [F(v[1]) for v in selected]==[F(1,2),1,2,4]
        assert len({v[3] for v in selected})==1
        cells = [label,'0' if a=='0' else '1 or 2',selected[0][3],*[v[4] for v in selected]]
        assert '| '+' | '.join(cells)+' |' in anchor
robust = read('ContactSlewRobust.md')
table = read('contact-slew-robust.txt').splitlines()[1:]
assert len(table)==128 and '128 settings' in robust
for row in table:
    g,s,a,h,n,size,best,zero,count = row.split()
    if (g,s,a)==('channel','1','1'):
        assert zero=='9'
        band = 'Unrestricted' if h=='free' else h
        schedule = 'Empty' if best=='-' else best.replace(',',', ')
        assert f'| {band} | {count} | {n} | {schedule} |' in robust
assert 'h + 2a' in robust and 'observer does not use h' in robust
