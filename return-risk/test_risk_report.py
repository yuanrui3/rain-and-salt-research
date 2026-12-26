from check_risk_report import check
from test_risk_evaluation import text

check(text)
for old,new in [('8,870','8,869'),('Bit 1 | 2','Bit 1 | 3'),
                ('| All | Oracle |','| All | Free |'),
                ('| -3 | Bit 4 |','| -4 | Bit 4 |'),
                ('| 1 | yes |','| 1 | no |')]:
    assert old in text
    try:
        check(text.replace(old,new,1))
    except AssertionError:
        continue
    raise AssertionError('Altered report accepted')
print('PASS five altered reports rejected')

import re
from decimal import Decimal as D
from check_risk_report import span_limits
from decide_risk import interval
from fractions import Fraction as Q

for pattern,change in [('uncertainty spans [^ ]+', 'uncertainty spans 1.000000e+30.'),
                       ('Total cut enclosure width is [^ ]+', 'Total cut enclosure width is 9.000000e-16.'),
                       ('721 observations','7210 observations'),
                       ('## Normal chord','## Roughness'),
                       ('two bytes','three bytes')]:
    altered,n = re.subn(pattern,change,text,count=1)
    assert n==1
    try:
        check(altered)
    except AssertionError:
        continue
    raise AssertionError('Altered diagnostic accepted')
print('PASS five diagnostic and label corruptions')

cases = 0
for power in range(16,46):
    width = Q(7,10**power)
    for normal in (True,False):
        factor = 4 if normal else 1
        for scale in [0.,1e-4,.5,1-1e-14,1.,1+1e-14,2.,10.,1000.,1e8]:
            mse = float(width*factor)*scale
            a,b = interval(mse,width,normal)
            x = D(f'{mse**.5:.12f}')
            w = D(f'{float(width):.6e}')
            y = D(f'{b-a:.6e}')
            l,h = span_limits(x,w,factor)
            assert l<=y*D('1.000001') and y*D('0.999999')<=h
            cases += 1
print('PASS',cases,'rounded RMS interval widths around the square-root transition')
