"""Check scope and numerical claims against all four time reports."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    return [line.split() for line in (ROOT/'staf'/('rank-'+name+'.txt')).read_text().splitlines()]


def facts():
    sweep = rows('sweep')[1:]
    assert len(sweep)==36
    for mode in {r[1] for r in sweep}:
        group = {r[0]:r[2:] for r in sweep if r[1]==mode}
        assert group['summary']==['18','0','0']
        assert all(group[k]==['0','-'] for k in ('first','full','add54','add60'))
        assert int(group['six'][0])==(87 if mode.startswith('forward') else 88)
    env = rows('envelope')
    assert env[0]==['missing_codes','0']
    assert env[2][1:]==['88','88','0']
    assert env[4]==['closest','0','0','0','0','53','61','62','63','64']
    assert env[5][:2]==['least_separators','1']
    assert sum(r[1:]==['0','0','1'] for r in env)==18
    upper = rows('continuum')
    assert upper[0][1:]==env[3][0].split(',')
    assert upper[1][1::2]==['436','8','0']
    assert upper[2]==['widened_coordinates','0','of',str(2*96*7)]
    assert upper[3]==['unresolved_pairs','0','of',str(96**2),'minimum_gap','1']
    inner = rows('inner')
    endpoints = 2*96*5*64*2
    assert inner[0][3:]==[str(endpoints),'0','0']
    assert inner[1]==['decimal_checks',str(192*7*3),'outside','0']
    yield f'None of the {96**2:,} opposing candidate pairs'
    yield f'[{int(env[5][2]):,} pairs]'
    yield f'all {endpoints:,} rounding endpoints'
    yield '15 to 225 seconds was allowed separately'
    yield 'minimum for fixed raw selections'
    yield 'does not cover a new surface, exposure drift or floating-point rendering'


if __name__=='__main__':
    text = (ROOT/'PAPER.md').read_text()
    for phrase in facts():
        assert phrase in text,phrase
    print('PASS sweep, envelope, interval and finite transfer statements')
