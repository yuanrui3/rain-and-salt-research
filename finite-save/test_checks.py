from fractions import Fraction as Q
from check_report import check
from report_table import render
from layout import ZERO,ONE

good = ((2,1,0,Q(1,10)),False,[],ZERO,(.125,.5))
bad = ((4,2,1,Q(3,10)),False,[(ZERO,ONE)],ONE,(.75,.25))
example = {(None,None):((0,2),[good]*3,ZERO)}
for p in (16,24,32,48):
    for key in ((p,None),(None,p),(p,p)):
        example[key] = ((0,2),[good,bad,good],ONE)
text = render(example,2)
check(text,2)
for old,new in [('Both 16 | 6','Both 16 | 5'),('Both 24 | 9 | 0','Both 24 | 9 | 1'),
                ('Ideal |  | 0 | 2 | 2','Ideal |  | 0 | 2 | 4'),
                ('All | 0.750','All | 0.125'),('1/10','-1/10'),
                ('1.000000000000000','0.000000000000000'),('None of','Some of')]:
    assert old in text
    try:
        check(text.replace(old,new,1),2)
    except AssertionError:
        continue
    raise AssertionError('Altered table accepted')
print('PASS synthetic report and seven altered reports')
