"""Exact checks on a constructed two-issue comparison."""
from fractions import Fraction as F
from pathlib import Path

def check():
    capacity=F(297,5)
    x=capacity-8
    def score(p):
        admitted=min(p,10,capacity-x)
        return int(x+admitted>=capacity-1 and p-admitted<=1)
    assert score(7)==score(9)==1 and score(F(13,2))==score(10)==0
    values=[]
    text=Path(__file__).with_name('Choice.md').read_text()
    for i,j in ((8,2),(6,8)):
        assert F(3*i+j,4)==F(13,2)
        prob=F(3*score(i)+score(j),4)
        values.append(2*prob-1)
        assert f'| {i}, {j} | 6.5 | {prob} |' in text
    assert sum(values)==0 and sum(max(v,0) for v in values)/2==F(1,4)
    print('PASS interval boundaries and equal-input forecast comparison')

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check()
