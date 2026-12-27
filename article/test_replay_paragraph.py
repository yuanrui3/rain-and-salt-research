"""Cross-check the compact paper's offline storage comparison."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
paper = (root/'article/ShortPaper.md').read_text()


def rows(name):
    return [line.split() for line in (root/'normal-geometry'/name).read_text().splitlines()]


original = next(x for x in rows('replay-source.txt') if x[:3]==['4','0','fixed'])
rounded = next(x for x in rows('replay-source.txt') if x[:3]==['4','13','fixed'])
assert min(map(float,original[3:]))>0>max(map(float,rounded[3:]))
witness = next(x for x in rows('replay-balance-residuals.txt') if x[:2]==['4','13'])
assert float(witness[8])<.134 and '../normal-geometry/ReplaySource.md' in paper
row = next(x for x in rows('replay-guarantee.txt') if x[0]=='134')
assert min(map(float,row[1:3]))>0>max(map(float,row[3:5]))
assert row[5:7]==['0','2'] and int(row[9])==7620
scores = {x[0]:x for x in rows('replay-fidelity.txt')}
for key in ('protected_min','protected_max'):
    assert float(scores[key][3])>0
    assert float(scores[key][5])>float(scores['base'][5])
assert rows('replay-joint-repair.txt')[-1]==['minimum','exceeds','three']
size,n,r,m1,m2 = map(float,rows('replay-search.txt')[-1])
assert size==7632 and min(m1,m2)>0
assert n<float(scores['base'][4]) and r<float(scores['base'][5])
for phrase in ('13.4% before normalization','four extra bytes','at least four storm refinements',
               '7,616 to 7,632 bytes','../normal-geometry/ReplayGuarantee.md'):
    assert phrase in paper
