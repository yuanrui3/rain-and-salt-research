from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations_with_replacement,product
from one_heat import local_substitutions,global_substitutions

cuts = [(Q(i,8),Q(i,8)) for i in (1,3,5,7)]
count = 0
for keys in product((0,1),repeat=4):
    steps = [[(k,keys[:i].count(k),1+keys[:i].count(k))] for i,k in enumerate(keys)]
    for centers in combinations_with_replacement(range(5),3):
        table = [(Q(e,4),Q(h,4)) for e,h in zip((1,3,4),centers,strict=True)]
        exact = defaultdict(Q)
        for j in range(1,16,2):
            heat = Q(j,16)
            restored = next(h for e,h in table if heat<=e)
            for t in (0,1):
                pair = tuple(sum(k==t and v>x for k,(x,y) in zip(keys,cuts,strict=True))
                             for v in (heat,restored))
                if pair[0]!=pair[1]:
                    exact[pair] += Q(1,8)
        assert local_substitutions(cuts,steps,table)==exact==global_substitutions(cuts,steps,table,[0,0])
        count += 1
print('PASS',count,'exact integrated substitutions including omitted and simultaneous states')
