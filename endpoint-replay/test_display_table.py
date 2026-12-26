from fractions import Fraction as F
from endpoint_bytes import M
from display_table import build


def fixture(*cuts):
    return ([(x,x) for x in cuts],[[(0,i,i+1)] for i in range(len(cuts))],
            [[(i,i) for i in range(len(cuts)+1)]])

a,b,c,d = (F(i,7) for i in range(1,5))
assert build({2:fixture(a,c),3:fixture(b,d)})==('fits',(2,4,{2:1,3:1}))
assert build({2:fixture(a),3:fixture(b)})==('fits',(1,0,{2:1,3:1}))
assert build({2:fixture(F(1,3*M),F(2,3*M))})[0]=='collision'
for data in [{2:fixture(F(1,M))},{2:fixture(a),3:fixture(a)}]:
    try:
        build(data)
    except ArithmeticError:
        continue
    raise AssertionError('Uncertified cut accepted')
print('PASS common display grid, collision and coincidence controls')
