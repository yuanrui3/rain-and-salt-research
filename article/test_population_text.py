"""Check the full-bank qualification in the short paper."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
note = (root/'contact/ActionPopulation.md').read_text()
paper = (root/'article/ShortPaper.md').read_text()
rows = [line.split() for line in (root/'contact/action-population.txt').read_text().splitlines()]
for seed in ('142','251'):
    sizes, = [list(map(int,r[2:])) for r in rows if r[:2]==['sizes',seed]]
    assert sum(sizes)==37696 and sizes[0]>.98*37696
    values = {r[2]:r[3:] for r in rows if r[:2]==['means',seed]}
    assert len(values)==13
    row = values['id']
    assert row[:2]==['1','-1']
    assert '| '+seed+' | '+' | '.join(f'{float(v):.5%}' for v in row[2:6])+' |' in note
    if seed=='142':
        for term in [*map(float,row[7:9]),float(row[-1]),float(row[4])-float(row[5])]:
            assert f'{term*1e6:+.2f}'.replace('-','−') in note
    cells = []
    for channel in ('level','roughness','normal'):
        changed = []
        for action,word in [('add','add'),('half','halve'),('dry','subtract'),('clear','clear')]:
            signs = values[action+'_'+channel][:2]
            assert '0' not in signs and signs!=['-1','1']
            if signs==['1','-1']:
                changed.append(word)
        cells.append(', '.join(changed).capitalize())
    assert '| '+seed+' | '+' | '.join(cells)+' |' in note
assert '../contact/ActionPopulation.md' in paper and 'both phases' in paper
