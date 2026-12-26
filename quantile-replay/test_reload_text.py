"""Enumerate assignments on the smallest common uniform sample space."""
from fractions import Fraction as Q
from math import lcm
from pathlib import Path

def verify(text):
    left = Q(1,2)
    size = 2**8-1
    right = Q((size+1)//2,size)
    n = lcm(left.denominator,right.denominator)
    a,b = int(left*n),int(right*n)
    original = [i<a for i in range(n)]
    replay = [j<b for j in range(n)]
    # The intersection can have every integer cardinality between
    # max(0,a+b-n) and min(a,b). Each such overlap is attainable.
    best = min(Q(a+b-2*k,n) for k in range(max(0,a+b-n),min(a,b)+1))
    assert Q(sum(x!=y for x,y in zip(original,replay,strict=True)),n)==best
    for candidate in (replay,original):
        assert Q(sum(x!=y for x in original for y in candidate),n*n)==Q(1,2)
    title = '**Why the same distribution can give a different reload.**'
    assert text.count(title)==1
    paragraph = text.split(title)[1].split('\n\n')[0]
    for phrase in (f'probability {right}.',f'mismatch probability of {best}.',
                   'independent reload disagrees with the original half the time',
                   'constructed example'):
        assert paragraph.count(phrase)==1

if __name__=='__main__':
    article = (Path(__file__).resolve().parents[1]/'PAPER.md').read_text()
    verify(article)
    for a,b in [('128/255','127/255'),('1/510','1/255'),('half the time','rarely'),
                ('constructed example','measured effect')]:
        try:
            verify(article.replace(a,b))
        except AssertionError:
            continue
        raise AssertionError('Corrupt reload claim accepted')
    print('PASS finite coupling, two product laws and four altered claims')
