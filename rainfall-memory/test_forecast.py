"""Invented groups verify the forecast aggregation. No measured input."""
from fractions import Fraction as Q
from unittest.mock import patch

from archive import CELLS
from forecast import rows, score, reproduce
from updates import checked
from check_forecast import parse


def example():
    return {(soil,p,t):tuple((Q(t+(3 if soil=='L' else 0)+d),Q(1))
                             for d in (-1,0,1)) for soil,p,t in CELLS}


def broken(data):
    for key,pred in checked(data):
        pred['apply4'] += Q(1,10**19)
        yield key,pred


def test():
    data = example()
    report = rows(data)
    out = report.splitlines()
    assert len(parse(report))==26
    for before,after in [('H gap4 9 2','H gap4 9 3'),('all_textures 1','all_textures 0'),
                         ('better better','tie better'),('H 0 27 0','H 0 26 0')]:
        try:
            parse(report.replace(before,after,1))
        except AssertionError:
            continue
        raise AssertionError('accepted corrupted report')
    assert len(out)==29
    assert 'H all 27 2 3 0 1 0 better better' in out
    assert 'H L 9 3 3 0 1 0 better better' in out
    assert 'H SL 9 3/2 3 0 1 0 better better' in out
    assert 'H gap4 9 2 4 0 1 0 better better' in out
    assert 'T all 27 0 0 0 0 0 tie tie' in out
    assert 'decision H pooled 1 all_textures 1' in out
    assert 'decision T pooled 0 all_textures 0' in out
    assert 'recent_vs_early H 0 27 0' in out
    assert rows(data)==rows({k:tuple(reversed(data[k])) for k in reversed(data)})
    drop = {(s,p,t):tuple((Q(1+(19 if s!='L' and t==4 else 0)+j),Q(1))
                          for j in (-1,0,1)) for s,p,t in CELLS}
    lines = rows(drop).splitlines()
    assert 'below_range H 0 0 9 0 0' in lines
    assert 'recent_vs_early H 27 0 0' in lines
    assert 'H L 9 0 0 19 0 0 worse worse' in lines
    assert 'decision H pooled 0 all_textures 0' in lines
    with patch('forecast.checked',broken):
        try:
            score(data,0)
        except ArithmeticError as exc:
            assert str(exc)=='forecast mismatch'
        else:
            raise AssertionError('missed prediction change')
    try:
        reproduce(135,data)
    except ArithmeticError as exc:
        assert str(exc)=='earlier aggregate changed'
    else:
        raise AssertionError('original aggregate check missing')
    print('PASS exact means, decisions, range, prediction, input and report checks')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
