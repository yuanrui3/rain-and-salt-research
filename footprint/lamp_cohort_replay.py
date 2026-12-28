"""Bound sensitivity of both endpoints to changes in signed lamp values."""
from fractions import Fraction as F
from lamp_cohort_fixture import HERE

def margins():
    data=(HERE/'lamp-cohort-radius.txt').read_text().splitlines()[1:]
    rows={(a,b):F(n,d) for a,b,n,d,*rest in (map(int,x.split()) for x in data)}
    lower=min(rows[18127586,0],rows[18127586,2])
    upper=rows[18127587,3]
    assert lower>0 and upper<0
    return lower,upper

def decision(error):
    lower,upper=margins()
    return lower>2*error,upper<=-2*error

if __name__=='__main__':
    assert __debug__
    a,b=margins()
    print('lower_strict_limit upper_inclusive_limit')
    print(f'{float(a/2):.10e}',f'{float(-b/2):.10e}')
    print('error lower upper')
    for k in (13,12):
        print(f'1e-{k}',*map(int,decision(F(1,10**k))))
