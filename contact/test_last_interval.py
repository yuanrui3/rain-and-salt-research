"""Reconstruct the residual geometry and combine only the existing decisions."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path

from check_position import snapshots, specification
from cover_eliminate import lines
from cover_report import coefficients
from endpoint_cover import segments

HERE = Path(__file__).resolve().parent


def test():
    table = snapshots()
    both = {((0,0),(1,1)), ((0,Q(1,6)),(Q(25,81),1))}
    extra = {((0,Q(1,3)),(Q(9,17),Q(9,17))),
             ((0,Q(32,81)),(Q(49,81),1)),
             ((Q(9,17),Q(9,17)),(Q(19,27),1))}
    for mode, expected in [('final',both),('moved',both|extra)]:
        rows = specification(table,2,Q(0),mode)
        functions = [row[0][:2] for row in rows.values()]
        assert set(lines(functions)) == expected
        assert set(segments(coefficients(2,mode))) == expected

    def lengths(parts):
        return sorted(max(b-a for a,b in pair) for pair in parts)

    assert lengths(both) == [0,Q(56,81)]
    assert lengths(extra) == [Q(8,27),Q(1,3),Q(32,81)]
    assert Q(3,2)*max(lengths(extra)) == Q(48,81) < max(lengths(both))

    outcome = {}
    for row in (HERE/'slope.txt').read_text().splitlines():
        fields = row.split()
        if fields[0] != 'case':
            continue
        _,e,x,a,b,old,new,_ = fields
        key = e,x,a,b
        assert key not in outcome
        outcome[key] = new if old == 'unresolved' else old
    assert len(outcome) == 312
    for row in (HERE/'cover.txt').read_text().splitlines():
        _,x,other,_,_,_,forward,back,status,*_ = row.split()
        key = '0',x,'moved',other
        assert outcome[key] == 'unresolved' and forward == 'yes'
        if status == 'tie':
            assert back == 'yes'
            outcome[key] = 'equal'
    pending = [k for k,v in outcome.items() if v == 'unresolved']
    assert pending == [('0','2','moved','final')]
    outcome[pending[0]] = 'equal'
    assert Counter(outcome.values()) == {'equal':150,'smaller':106,'larger':56}
    print('PASS five segments, strict distance separation and 312 classifications')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
