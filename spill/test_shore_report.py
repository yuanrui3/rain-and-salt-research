"""Check the text tables against the archived report and reject altered evidence."""
from fractions import Fraction as F
from pathlib import Path

from audit_shore import audit, numbers
from shore import direct

HERE = Path(__file__).resolve().parent


def check(table,article):
    for row in table[1:6]:
        p = row.split()
        assert '| '+' | '.join(p[:6]+[p[7]+' / '+p[6],p[-1]])+' |' in article
    for row in table[-4:]:
        mode,channel,n,m,b,_,_ = row.split()
        name = 'Analytic' if mode=='reference' else 'Learned'
        assert f'| {name} | {channel.capitalize()} | {n} | {float(m):.6f} | {float(b):.6f} |' in article
    witnesses = dict(zip(('Site A','Site B','Material A','Material B'),
                         table[11].split()[-2:]+table[13].split()[-2:],strict=True))
    assert all(row.split()[-2:]==table[13].split()[-2:] for row in table[14:])
    for row in article.splitlines():
        if not row.startswith(('| Site A |','| Site B |','| Material A |','| Material B |')):
            continue
        _,label,events,stages,a,b,_ = row.split('|')
        history = numbers(events.replace('−','-'))
        assert history == numbers(witnesses.pop(label.strip()))
        _,profile,levels = direct(history)
        assert levels == list(numbers(stages))
        assert profile == (F(a.strip()),)*8+(F(b.strip()),)*8
    assert not witnesses


def corruptions(table):
    for ix,change in [(1,0),(3,7),(5,-1),(7,3),(9,2),(11,-1),(13,3),(14,4),(15,2),(16,5)]:
        data = table.copy()
        tokens = data[ix].split()
        tokens[change] = '99'
        data[ix] = ' '.join(tokens)
        try:
            audit(data)
        except AssertionError:
            continue
        raise ValueError((ix,change))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    table = (HERE/'shore.txt').read_text().splitlines()
    audit(table)
    check(table,(HERE/'ShoreResults.md').read_text())
    corruptions(table)
    print('Five groups, four material rows, four examples and ten rejected edits verified')
