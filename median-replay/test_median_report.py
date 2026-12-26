"""Verify both decision signs, equality and ambiguity on invented measurements."""
from fractions import Fraction as Q
from median_report import report
from check_median_report import check
from risk_report import report as prior_report
from median_loss import decide

base = {'Midpoint':(.4,.1),1:(.4,.09),4:(.4,.08),8:(.4,.08),
        'Free':(.55,.06),'Oracle':(.4,.07),'One heat':(.8,.01)}
ref = {m:base for m in (2,3,4,'All')}
decisions = {k:('yes','no') for k in (1,4,8)}
prior = prior_report(16,{1:8870,4:8876,8:8884},Q(0),[(ref,decisions,('1','none'))]*2)
products = []
for value,diameter in ((.09,.8*.96**.5),(.11,.8)):
    data = {m:(diameter,value) for m in (2,3,4)}
    data['All'],choices = decide(data,base,Q(1,10**24),False)
    products.append((ref,data,choices))
text = report(products,None)
check(text,prior)
assert '| Equal blend | yes |' in text and '| Equal blend | no |' in text
for a,b in [(f'{.8*.96**.5:.12f}','0.550000000000'),('| -2 | Median heat','| -3 | Median heat'),
            ('| Equal blend | yes |','| Equal blend | no |'),('8,868','8,866'),
            ('0.400000000000','0.400000000003'),('## Normal chord','## Roughness'),
            ('0.300000000000','0.210000000000')]:
    assert a in text
    try:
        check(text.replace(a,b,1),prior)
    except AssertionError:
        pass
    else:
        raise AssertionError((a,b))
blocked = report(None,(-3,72,1050,Q(2,5),Q(3,5),Q(1,3),Q(2,3)))
check(blocked,prior)
assert 'No decisions.' in blocked
try:
    check(blocked.replace('1050 s','1051 s'),prior)
except AssertionError:
    pass
else:
    raise AssertionError('Bad ambiguity clock accepted')
print('PASS both comparison signs, unresolved record and eight altered claims')

from math import sin,pi
from random import Random
from decimal import Decimal as D
rng = Random(991)
for _ in range(1000):
    angles = [pi*rng.random() for j in range(16)]
    r = D(f'{max(2*sin(t/4) for t in angles):.12f}')
    actual = D(f'{max(2*sin(t/2) for t in angles):.12f}')
    assert abs(actual-2*r*(1-r*r/4).sqrt())<=3*D('1e-12')
same = {m:(.8,.1) for m in (2,3,4)}
assert decide(same,base,Q(0),False)[1]['Midpoint']=='no'
assert decide(same,base,Q(9,10**16),False)[1]['Midpoint']=='no'
near = {m:(.8,1e-10) for m in (2,3,4)}
almost = dict(base,Midpoint=(.4,1e-10),Free=(.45,1e-10))
assert decide(near,almost,Q(9,10**16),True)[1]['Midpoint']=='unresolved'
print('PASS 1,000 rounded peak identities, equal risk and unresolved comparison')

# A small but well resolved improvement should survive the printed
# uncertainty check even when much smaller than sqrt(1e-15).
x = (.1**.5-1e-9)**2
fine = {k:(.8,x) for k in (2,3,4)}
fine['All'],choices = decide(fine,base,Q(1,10**24),False)
assert choices['Midpoint']=='yes'
near_text = report([products[0],(ref,fine,choices)],None)
check(near_text,prior)
head,tail = near_text.split('## Roughness')
try:
    check(head+'## Roughness'+tail.replace('| Equal blend | yes |','| Equal blend | no |'),prior)
except AssertionError:
    pass
else:
    raise AssertionError('Small resolved gain incorrectly accepted as a loss')
print('PASS altered decision at one billionth RMS')

for a,b in [('midpoint 1/2','midpoint 5/9'),('2/5','4/7'),('record 72','record 0'),
            ('1/3 and 2/3','1/4 and 3/4'),('1/3 and 2/3','2/5 and 3/5')]:
    assert a in blocked
    try:
        check(blocked.replace(a,b),prior)
    except AssertionError:
        continue
    raise AssertionError('False unresolved record accepted')
print('PASS five altered midpoint certificates')
