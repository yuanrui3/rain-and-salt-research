"""Guard denominators, primary transitions and sharp boundary labels."""
from pathlib import Path

root = Path(__file__).resolve().parent
doc = (root/'ContactRate.md').read_text()
proof = (root/'ContactRateEdge.md').read_text()
lines = (root/'contact-rate.txt').read_text().splitlines()
cases = [line.split() for line in lines[1:485]]
summary = [line.split() for line in lines[486:]]
assert len(summary)==36 and len(cases)*9==4356
assert '4,356 sets' in doc
for row in summary:
    if row[:2]==['0','1']:
        assert '| '+' | '.join(row[2:])+' |' in doc
        if row[2]=='40':
            a,b,c,d,e = map(int,row[3:])
            assert f'{a+b} of {a+b+c+d+e} conditions became inconsistent' in doc
            assert f'Only one of {b+d+e} previously ambiguous' in doc and d==1
primary = [r for r in cases if r[:2]==['0','1'] and len(r[-1])>1]
for index,target in [(8,('return','10','C')),(10,('return','0','9'))]:
    gained = [(r[2],r[3],r[index]) for r in primary if r[index]!='-' and len(r[index])==1]
    assert gained==[target]
assert 'Censored for 40 ≤ K < 50 | K ≥ 50' in proof
assert 'Last resolved at 9 for 79 ≤ K ≤ 80 | K > 80' in proof
assert '10 + ε' in proof and '80 + ε' in proof

paper = (root.parent/'article'/'ShortPaper.md').read_text()
grid = next(row for row in summary if row[:3]==['0','1','40'])
a,b,c,d,e = map(int,grid[3:])
assert f'{a+b} of {a+b+c+d+e} conditions' in paper
assert f'{b+d+e} previously ambiguous conditions' in paper and d==1
assert 'only one gained a definite answer' in paper
assert '80 became inconsistent and 29 remained ambiguous' in paper and (b,e)==(80,29)
