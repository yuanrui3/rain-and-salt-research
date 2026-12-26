from fractions import Fraction as Q
from witness_check import lower_witness,upper_witness,sample

def point(x):
    return x,x


a,b,c = (22,3),(22,2),(22,1)
cuts = [point(Q(2,5)),point(Q(3,5))]
raw = [point(Q(1,5)),*cuts,point(Q(4,5))]
groups = [(0,0,[(1,1,1)]),(0,0,[(0,1,2)]),(0,0,[(0,1,1)]),(0,0,[(1,1,0)])]
table = [(point(Q(1,2)),point(Q(0))),(point(Q(1)),point(Q(1)))]
values = {a:[[0.],[.2]],b:[[1.],[.3]],c:[[.5],[.1]]}
def read(h,k):
    assert k==0
    return a if h<=Q(2,5) else b if h<=Q(3,5) else c


lower = (.5,0,0,a,b,c,3)
upper = (1.,2,0,0,b,a)
for half in (True,False):
    lower_witness(lower,cuts,raw,groups,read,values,half)
upper_witness(upper,cuts,table,read,values)
for idx,x in [(0,.4),(1,1),(3,b),(5,b),(6,4)]:
    altered = list(lower)
    altered[idx] = x
    try:
        lower_witness(altered,cuts,raw,groups,read,values,False)
    except AssertionError:
        continue
    raise AssertionError('Bad lower witness accepted')
for idx,x in [(0,.2),(1,3),(3,1),(4,c)]:
    altered = list(upper)
    altered[idx] = x
    try:
        upper_witness(altered,cuts,table,read,values)
    except AssertionError:
        continue
    raise AssertionError('Bad upper witness accepted')
try:
    sample(raw[::-1],lambda x:x)
except ArithmeticError:
    pass
else:
    raise AssertionError('Reversed cuts accepted')
print('PASS scalar witness replay, nine corrupted claims and reversed intervals')
