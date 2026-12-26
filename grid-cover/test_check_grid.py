from fractions import Fraction as Q
from grid_report import report
from check_grid import check

base = {1:6,2:3}
example = {r:{p:(k,0,0,k,None) for p in (16,24,32,48)} for r,k in ((1,7),(2,4))}
example[1][16] = 7,0,2,None,(4,0,3,2,1,1,4)
example[2][16] = 4,0,2,5,None
text = report(example,Q(1,100000),17,base,5)
check(text,5,base,10)
for key in ('18 bytes','bound is 17','1/100000','| 2 | 16 | 0 | 2 | 5 |','Impossible cell |','1 | 4 |'):
    assert key in text
    try:
        check(text.replace(key,key.replace('1','9',1) if '1' in key else 'Wrong |',1),5,base,10)
    except (AssertionError,AttributeError,ValueError):
        continue
    raise AssertionError('Corruption undetected '+key)
print('PASS example with an impossible cell and six altered claims')
