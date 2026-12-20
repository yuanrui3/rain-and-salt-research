"""Guard the condensed tables against a partial or misleading summary."""
from fractions import Fraction as F
from pathlib import Path

from audit_gate import audit

HERE = Path(__file__).resolve().parent


def verify(lines,text):
    audit(lines)
    table = [line for line in text.splitlines() if line.startswith('| ')]
    data = {tuple(r.split()[:2]):r.split()[2:] for r in lines[6:31]}
    assert len(data)==25
    assert lines[31].split()[2:]==data['opening_all','final']
    for tag,name in [('spill','Positive'),('zero','Zero'),('all','All')]:
        a,b,c,d,m,*_ = data['opening_'+tag,'final']
        assert f'| {name} | {a} / {b} | {c} / {int(d):,} | {m} |' in table
    for (schedule,method),fields in data.items():
        if schedule in ('opening_zero','opening_spill'):
            continue
        if schedule=='open_all':
            label,desc = 'Always open','All five methods'
        elif schedule=='closed_all':
            label = 'Always closed'
            desc = 'Height alone' if method=='height' else 'Each of the other four'
        else:
            label = 'Opens at tick 4'
            desc = {'initial':'Initial graph throughout','final':'Final graph throughout',
                    'height':'Height alone','timestamps':'Retained levels with timestamps',
                    'intervals':'Separate records on either side of the edit'}[method]
        a,b,c,d,m,*_ = fields
        assert (b,d)==('360','5760')
        assert f'| {label} | {desc} | {a} | {c} | {m} |' in table
    primary = lines[31].split()
    assert f'in {primary[2]} of {primary[3]} paired histories' in text
    assert f'other {int(primary[3])-int(primary[2])} pairs' in text
    assert f'gap of **{F(primary[6])}**' in text
    for i,what in [(1,'mask trials'),(2,'distinct history')]:
        total = sum(int(row.split()[i]) for row in lines[2:5])
        assert f'{total:,} {what}' in text
    for entry in lines[-4:]:
        mode,key,n,total,high,first = entry.split()
        label = {'reference':'Analytic','neural':'Learned'}[mode]
        assert first==primary[7] and n==primary[2]
        assert f'| {label} | {key.capitalize()} | {n} / {total} | {float(high):.8f} |' in table


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    lines = (HERE/'gate.txt').read_text().splitlines()
    text = (HERE/'GateResults.md').read_text()
    verify(lines,text)
    for old in ('22 / 5,760','190 | 848','0.02371042','34,560 mask trials'):
        assert old in text
        try:
            verify(lines,text.replace(old,'0'))
        except AssertionError:
            continue
        raise AssertionError('unchecked edit')
    print('Passage tables, pair counts, material witnesses and four rejected edits verified')
