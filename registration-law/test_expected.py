"""Exercise the full report on known artificial comparisons."""
from fractions import Fraction as Q
from pathlib import Path

from expected import report
from test_risk import grid
from check_expected import verify


def test():
    text = Path(__file__).with_name('results.txt').read_text('ascii')
    fields = [grid(lambda x,y: abs(x*y)-Q(1,4)),grid(lambda x,y:x*y),
              grid(lambda x,y:0),grid(lambda x,y:x*(2*abs(y)-1)+Q(1,10))]
    example = report(fields,text)
    assert example.splitlines()[-4:]==[
        'rough8 -1/12 1/12 reversal 1/144 reversal',
        'normal8 0 0 tied 1/9 reversal',
        'rough12 0 0 tied 0 tied',
        'normal12 1/10 1/10 positive 1/9 unresolved']
    assert len(verify(example,text))==13
    for old,new in [('unresolved','excluded'),('neither','table'),('1/144','0'),
                    ('123/256','121/256'),('1/3','1/4'),('0 0 tied','0 0 positive')]:
        assert old in example
        try:
            verify(example.replace(old,new,1),text)
        except AssertionError:
            continue
        raise AssertionError('missed change in '+old)
    try:
        report(fields[:3],text)
    except ValueError:
        pass
    else:
        raise AssertionError('accepted missing comparison')
    print('PASS expected error report, omitted channel and six changes')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
