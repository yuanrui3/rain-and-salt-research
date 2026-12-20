"""Synthetic result reconstruction and rejection of invalid certificates."""
from fractions import Fraction as F
from itertools import product
from study import compare
from check_results import inspect


def tests():
    total = 0
    for values,convex in product(product((0,1,2),repeat=4),(False,True)):
        data = [(t,v,v,t%2) for t,v in enumerate(values,1)]
        row = compare(data,convex)
        assert all(isinstance(z,F) for z in row[:-1])
        inspect({t:(2*v,2*v) for t,v,_,_ in data},convex,row[:-1],row[-1])
        total += 1
    data = [(t,v,v,t%2) for t,v in enumerate((1,2,1,1),1)]
    exact = compare(data,True)
    raw = {t:(2*v,2*v) for t,v,_,_ in data}
    changes = []
    for j in range(9):
        bad = list(exact)
        bad[j] += F(1,100)
        changes.append(bad)
    for proof in ('-', '1,2', '1,2,4', '1,3,4|1,2,4', '1,2,4|1,2,4', '4,2,1'):
        changes.append((*exact[:-1],proof))
    for bad in changes:
        try:
            inspect(raw,True,bad[:-1],bad[-1])
        except AssertionError:
            continue
        raise AssertionError('accepted a corrupted certificate')
    return total,len(changes)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    n,m = tests()
    print('PASS',n,'synthetic reports and',m,'rejected changes')
