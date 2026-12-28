"""Check every manuscript count against its corresponding archived search."""
from pathlib import Path

root = Path(__file__).resolve().parent
def read(name):
    return (root/name).read_text()
doc = read('ScheduleFault.md')
edge = read('ScheduleFaultEdge.md')
lines = read('schedule-fault.txt').splitlines()
assert len(lines)==7
for row in lines[1:]:
    name,channel,exact,excess,active,one,loss,upper,witness,r,n,b0,b1 = row.split()
    assert int(exact)==1 and float(excess)==0
    assert f'| {name} | {channel} | {active} | {one} | {loss} | {upper} |' in doc
    assert (loss!=upper)==(name=='endpoint')
    if name=='both':
        assert witness=='30,7' and float(n)>0 and float(r)<0
        assert 'storm pairs 30 and 7' in doc and one=='164'
initial,robust = [s.split() for s in read('schedule-fault-edge.txt').splitlines()[1:]]
reserved,box1,box2 = [s.split() for s in read('schedule-fault-check.txt').splitlines()]
assert robust[3]=='17' and '**17**' in edge and reserved[3:]==[robust[3],*robust[6:]]
assert robust[6].replace(',',', ') in edge
assert '−4.115082 × 10⁻⁸' in edge and '−9.359110 × 10⁻⁹' in edge
assert f'{float(robust[7]):.6e}'=='-4.115082e-08' and f'{float(robust[8]):.6e}'=='-9.359110e-09'
assert all(f'{int(v):,}' in edge for v in [initial[3],initial[5],robust[2],reserved[2]])
low = max(int(initial[3]),int(box1[3]),int(box2[3]))
high = min(int(initial[3])+int(initial[5]),int(box1[4]),int(box2[4]))
assert low<high and f'{low:,} to {high:,}' in edge
assert '17 of the 2⁴⁴' in read('ShortPaper.md')
