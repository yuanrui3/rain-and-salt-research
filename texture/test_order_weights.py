"""Rebuild weather-order comparisons from the two encodings, without difference rows."""
from fractions import Fraction as Q
from pathlib import Path

here = Path(__file__).resolve().parent
eps = Q(1,10**12)
data = {}
for line in (here/'response.txt').read_text().splitlines()[1:]:
    cells = line.split()
    if cells[0]=='counts' or cells[2]=='mean' or cells[3]=='difference':
        continue
    step,channel,tile,name = cells[:4]
    key = int(step),channel,int(tile),name
    assert key not in data
    left,right,average = map(Q,cells[6:9])
    assert abs((left+right)/2-average)<eps
    data[key] = left,right
assert len(data)==64
doc = (here/'OrderWeights.md').read_text()
paper = (here.parent/'PAPER.md').read_text()
assert '73,896' in paper and '393,600' in paper
summary = []
for step in (2,10):
    for channel in ('normal','roughness'):
        def values(name):
            return [data[step,channel,t,name] for t in range(72814,72822)]
        full,offset = values('full'),values('offset')
        delta = [[x-y for x,y in zip(o,f)] for o,f in zip(offset,full)]
        rain,cold = [sum(row)/8 for row in zip(*delta)]
        counts = [sum(x< -eps for x in row) for row in zip(*delta)]
        assert min(abs(v) for row in delta for v in row)>eps
        def weighted(p):
            return sum(p*x+(1-p)*y for x,y in delta)/8
        assert weighted(Q(1,2))< -eps
        if channel=='normal':
            assert rain< -eps and cold>eps
            p = cold/(cold-rain)
            assert weighted(p)==0
            lo,hi = {2:(266700,266704),10:(314444,314447)}[step]
            assert weighted(Q(lo,10**6))>eps and weighted(Q(hi,10**6))< -eps
            assert f'{lo/10000:.4f}–{hi/10000:.4f}%' in doc
            assert (1 if step==10 else -1)*weighted(Q(3,10))>eps
            crossing = f'{float(100*p):.4f}%'
            if step==2:
                reduction = -weighted(Q(1,2))*16/sum(map(sum,full))
                for v in (reduction,1-Q(73896,393600)):
                    assert f'{float(100*v):.2f}%' in doc
        else:
            assert max(rain,cold)< -eps
            crossing = 'none'
        def show(x):
            return f'{float(10**6*x):+.6f}'.replace('-','−')
        summary.append(f'| {step} | {channel} | {show(rain)} | {show(cold)} | {counts[0]} | {counts[1]} | {crossing} |')
assert summary==[r for r in doc.splitlines() if r.startswith(('| 2 |','| 10 |'))]
print('PASS order reweighting, 64 method rows, four summaries, both tie brackets and 30% comparison')
