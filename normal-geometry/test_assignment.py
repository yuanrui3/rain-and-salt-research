from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from random import Random


def bounds(x,y,k):
    increments = sorted(b-a for a,b in zip(x,y))
    return sum(x)+sum(increments[:k]),sum(x)+sum(increments[len(x)-k:])


def verify(x,y):
    for k in range(len(x)+1):
        totals = [sum(y[i] if i in s else x[i] for i in range(len(x)))
                  for s in combinations(range(len(x)),k)]
        assert bounds(x,y,k)==(min(totals),max(totals))


def main():
    # Directly project the four contrast vectors along the two unit lights.
    contrasts = [(F(10,13),0,0),(F(6,5),0,0),(0,F(6,5),0),(0,0,F(-2,5))]
    def project(axis):
        return [sign*F((v[axis]+v[2])**2,2)
                for sign,v in zip((-1,1,1,1),contrasts)]
    x,y = project(0),project(1)
    verify(x,y)
    text = Path(__file__).with_name('Assignment.md').read_text()
    assert text.count('\n|')==6
    totals = []
    for j in range(4):
        value = sum(y[i] if i==j else x[i] for i in range(4))
        totals.append(value)
        assert f'| {j+1} | {value} |'.replace('-','−') in text,(j,value)
    assert min(totals)<0<max(totals)
    assert sum(totals)/4 not in totals
    rng = Random(174)
    for n in range(1,11):
        for _ in range(12):
            verify([rng.randint(-3,3) for _ in range(n)],
                   [rng.randint(-3,3) for _ in range(n)])
    print('PASS two-direction assignment bounds and all four single swaps')


if __name__=='__main__':
    main()
