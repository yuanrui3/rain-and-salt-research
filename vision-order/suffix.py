"""Exploratory classification bound. Direct sums independent of the four-bit estimator."""
from fractions import Fraction as F
from itertools import product


def signed(word,initial):
    # Integer summation. Each transition-emission pair has common denominator 32.
    numerator = 0
    for states in product((0,1),repeat=len(word)):
        prior = initial
        n = 1
        for x,y in zip(states,word):
            n *= (7 if prior==x else 1)*(3 if x==int(y) else 1)
            prior = x
        numerator += n*(2*prior-1)
    return F(numerator,32**len(word))


def filter_gap(word,r):
    low,high = 1-r,r
    for bit in word:
        low,high = (7*low+high)/8,(low+7*high)/8
        low,high = low*(3-int(bit)*2)/4,high*(1+int(bit)*2)/4
    return high-low


def check():
    lines = {}
    for word in ('010001','000011','10001','00011'):
        complement = ''.join('1' if x=='0' else '0' for x in word)
        a,b = [signed(word,i) for i in (0,1)]
        assert signed(complement,0)==-b and signed(complement,1)==-a
        for r in (F(0),F(1),F(1,2),F(2,7)):
            assert filter_gap(word,r)==(1-r)*a+r*b
        lines[word] = a,b
        print(word,'endpoints',a,b,'balanced',(a+b)/2)
    u,v = lines['010001'],lines['000011']
    assert tuple(value*262144 for value in u+v)==(-871,-121,2969,839)
    assert all(0 < -x < y for x,y in zip(u,v))
    lower = -sum(u)
    m,n = [sum(lines[word])/2 for word in ('10001','00011')]
    assert (m*16384,n*16384)==(-41,199)
    assert 0 < -m < n and -2*m >= lower
    assert lower==F(31,8192)
    for length in range(5,9):
        groups = {}
        ordered = 0
        for word in product((0,1),repeat=length):
            gap = filter_gap(word,F(1,2))
            key = word[-1],sum(word[:-1])
            groups[key] = groups.get(key,0)+gap
            ordered += abs(gap)
        count = sum(map(abs,groups.values()))
        print(length,'count risk',(1-count)/2,'ordered risk',(1-ordered)/2,'excess',(ordered-count)/2)
        assert (ordered-count)/2 >= lower
        if length==5:
            assert (ordered-count)/2==F(13,2048)


if __name__=='__main__':
    assert __debug__
    check()
