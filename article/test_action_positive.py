"""Check the matched study tables against the archived output."""
from fractions import Fraction
from pathlib import Path

root = Path(__file__).resolve().parents[1]
paper = (root/'article/ShortPaper.md').read_text()
note = (root/'contact/ActionPositive.md').read_text()
rows = [r.split() for r in (root/'contact/action-positive.txt').read_text().splitlines()]
banks = {tuple(map(int,r[1:4])):list(map(int,r[4:])) for r in rows if r[0]=='bank'}
assert len(banks)==8 and all(sum(z)==1178*32 for z in banks.values())
seeds = (142,251)
eligible = 0
for seed in seeds:
    row = banks[seed,2,3]
    eligible += sum(row[-2:])
    assert '| '+' | '.join(f'{n:,}' for n in [seed,*row])+' |' in note
assert eligible==471 and sum(sum(banks[s,1,3][-2:]) for s in seeds)==4
assert '471 of 75,392' in note
loss = {(int(r[1]),r[4],r[5]):r[6:] for r in rows if r[0]=='loss' and r[2:4]==['2','3']}
assert len(loss)==24
for s in seeds:
    assert any(r[:4]==['mean_id_delta',str(s),'2','3'] and float(r[4])>0 for r in rows)
for a,title in [('add','Add eight'),('half','Floor halve'),('dry','Subtract four'),('clear','Clear')]:
    cells = []
    for c in ('roughness','normal'):
        for s in seeds:
            rev,tie,same,diff = loss[s,a,c]
            assert int(tie)==0 and int(rev)+int(same)==sum(banks[s,2,3][-2:])
            assert float(diff)*(1 if c=='normal' or a=='clear' else -1)>0
            assert loss[s,a,'level'][0]=='0'
            cells.append(rev)
    assert '| '+' | '.join([title,*cells])+' |' in note
for c in ('roughness','normal'):
    total = sum(int(v[0]) for (_,_,k),v in loss.items() if k==c)
    phrase = f'{total} of {eligible*4:,}'
    assert phrase in note and phrase in paper
r = rows[-1]
assert r[:8]==['first','142','3','15','2','3','add','roughness']
assert Fraction(int(r[8]),int(r[10]))<Fraction(int(r[9]),int(r[10]))
assert float(r[11])>float(r[12])
assert '../contact/ActionPositive.md' in paper
