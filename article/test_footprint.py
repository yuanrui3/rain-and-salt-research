"""Rebuild the article table from both archives and check the motivating case."""
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
doc = (ROOT/'article/Footprint.md').read_text()
h = ROOT/'hodge'


def read(file):
    return [s.split() for s in (h/file).read_text().splitlines()]


scores = {(m,x,y,mode):list(map(float,data)) for tag,m,x,y,mode,*data in
          read('refine.txt') if tag=='score'}
assert len(scores)==144
for (m,x,y,mode),row in scores.items():
    if mode=='Site':
        assert row==scores[m,x,y,'Original'] and row[0]==0
primary = scores['analytic','0','0','Area']
base = scores['analytic','0','0','Original']
assert primary[0]==128 and 'changed 128 indices' in doc
assert f'from {base[2]:.6f} to {primary[2]:.6f} RMS' in doc
assert all(primary[j]<base[j] for j in (6,7))

tally = Counter()
seen = set()
for m,x,y,g,old0,new0,old5,new5,window,full,*_ in read('width.txt'):
    assert (m,x,y,g) not in seen
    seen.add((m,x,y,g))
    a,b = (scores[m,x,y,v] for v in ('Area','Original'))
    k = 4+int(g=='outside')
    won = a[k+2]<b[k+2]-1e-12
    lost = a[k]>b[k]+1e-12
    assert won==(old5=='win') and lost==(old0=='loss')
    for name in (m,'all'):
        for j,n in enumerate([1,won,won and lost,int(window),int(full)]):
            tally[name,j] += int(n)
assert len(seen)==96
labels = dict(analytic='Analytic',table='Lookup table',neural='Neural',all='All')
table = ['| '+v+' | '+' | '.join(str(tally[k,j]) for j in range(5))+' |'
         for k,v in labels.items()]
assert [r for r in doc.splitlines() if r.startswith('|')][2:]==table
assert f'in {tally["all",1]} of 96 comparisons' in doc
assert f'In {tally["all",2]} of those wins' in doc
flips = [p[12:16] for p in read('coherence.txt') if p[12]=='win' and p[15]=='loss']
assert flips==[['win','win','loss','loss']]*4
assert 'four reversals' in doc
assert len([s for s in read('pad.txt') if s[0]=='contrast' and s[8]==s[12]])==64
print('PASS article counts, both controls, 96 paired decisions and three earlier comparisons')
