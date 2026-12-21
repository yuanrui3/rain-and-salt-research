"""Which order distinctions disappear before or after a shared lookup?"""
from bisect import bisect_right
from fractions import Fraction as F
from stable import validate,greedy,count
from separate import minimum

D = 1<<16


def grid(x):
    a,b = F(x).as_integer_ratio()
    q,r = divmod(a*D,b)
    j = q+int(2*r>=b)
    assert j==(D*F(x)+F(1,2))//1 and 0<=j<=D
    return j


def tables(nights,path):
    validate(nights)
    levels = sorted({F(x) for pair in nights for h in pair for x in h})
    assert sorted(set(path))==path and path[0]>0 and path[-1]<len(levels)
    fixed = [D*(levels[i-1]+levels[i])/2 for i in path]
    rounded = [tuple(tuple(grid(x) for x in h) for h in pair) for pair in nights]
    intervals = [tuple(sorted(z)) for a,b in rounded for z in zip(a,b,strict=True)]
    cuts = greedy([(a,b) for a,b in intervals if a<b])
    assert minimum(intervals)==(sum(a==b for a,b in intervals),len(cuts))
    assert all(0<c<=D for c in cuts)
    encoders = [lambda x:x,lambda x:bisect_right(fixed,x),lambda x:bisect_right(cuts,x)]
    stats = [count(rounded,code) for code in encoders]
    groups = []
    for j in (0,1):
        same = [{i for i,(a,b) in enumerate(rounded) if code(a[j])==code(b[j])}
                for code in encoders]
        assert [len(s) for s in same]==[row[2+j] for row in stats]
        assert same[0]==same[2] and same[0]<=same[1]
        groups.append((same[0],same[1]-same[0],same[1]))
    return cuts,[row[0] for row in stats],groups
