"""Apply the verified common-normal enclosures to the published ratios."""
from fractions import Fraction as F
from pathlib import Path

from verify_tilt import validate
from tilt import LIMITS
from study import CUTS, readings, classify, check_decision, display, index, loss


def control():
    for scale in (F(1,100),F(1),F(37)):
        for ratio,lo,hi,t,expected in [
            (F(9,4), F(1), F(3,2), F(1,5), 'unresolved'),
            (F(9,4), F(3,2), F(3,2), F(1,5), 'unresolved'),
            (F(9,4), F(2), F(2), F(1,5), 'compatible'),
            (F(11,9), F(1), F(1), F(1,10), 'compatible'),
            (F(4), F(1), F(2), F(1,10), 'excluded')]:
            x,y = ratio*scale,scale
            assert classify(x,y,lo,hi,t) == expected
            check_decision(x,y,lo,hi,t,expected)
        assert classify(3*scale,2*scale,F(2),F(2),F(0)) == 'compatible'
        check_decision(3*scale,2*scale,F(2),F(2),F(0),'compatible')


def report(bounds, source):
    data = readings(source)
    print('tilt_deg lower upper lower_normal:width upper_box:width')
    for angle in LIMITS:
        low,high,ray,box = bounds[angle]
        print(angle,low,high,index(ray),index(box))
    print('tilt_deg sample min_error_pct_lower min_error_pct_upper at_1pct at_2pct at_5pct')
    for angle in LIMITS:
        lo,hi,_,_ = bounds[angle]
        for sample,x in data.items():
            a,b = loss(x,F(1),hi),loss(x,F(1),lo)
            decisions = []
            for t in CUTS:
                verdict = classify(x,F(1),lo,hi,t)
                check_decision(x,F(1),lo,hi,t,verdict)
                decisions.append(verdict)
            print(angle,sample,display(a,False),display(b,True),*decisions)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    control()
    brackets = validate()
    archive = Path(__file__).resolve().parent.parent/'cross-view'/'bounds.txt'
    report(brackets,archive.read_text(encoding='ascii'))
