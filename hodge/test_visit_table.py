"""Coverage, row duplication and terminal flags on an invented report."""
from test_visit_score import maps
from visit_score import evaluate
from visit_table import read, table, MATERIALS
from visit_figure import draw
from xml.etree import ElementTree as ET


def run():
    # All three labels use the same invented maps to exercise formatting.
    inputs = maps()
    lines = [s for m in MATERIALS for s in evaluate(m,inputs)]
    data = read(lines)
    rows = list(table(data))
    assert len(rows)==14 and len(set(rows))==14
    for label in ('view','bytes','terminal','half','drift','primary'):
        j = next(i for i,s in enumerate(lines) if s.startswith(label+' '))
        for replacement in ([],[lines[j]]*2):
            try:
                read(lines[:j]+replacement+lines[j+1:])
            except AssertionError:
                continue
            raise AssertionError('accepted repeated or absent '+label)
    # Build an explicit terminal disagreement, regardless of local rounding.
    def flag(s):
        if s.startswith('half analytic Commit Early 1 '):
            return 'half analytic Commit Early 1 0 175 7/2 3 4'
        if s.startswith('terminal analytic Commit Early 1 '):
            return 'terminal analytic Commit Early 1 1 1'
        return s
    changed = [flag(s) for s in lines]
    marked = list(table(read(changed)))[3].strip('|').split('|')
    assert all('†' not in v for v in marked[:5])
    assert '†' in marked[5] and '†' in marked[7]
    chart = draw(changed)
    assert len(ET.fromstring(chart).findall('.//{*}rect'))==28
    assert 'Writers disagreed' in chart


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
    print('PASS 12 archive mutations and terminal flags in the figure and table')
