from fractions import Fraction as Q
from weights_table import prepare,assign


def point(x):
    return x,x


edges = [Q(0),Q(1,3),Q(1)]
a,b,c = (3,0),(2,0),(1,0)
chains = {4:([point(Q(1,4))],[[(1,b,c)]]),
          2:([point(Q(1,6)),point(Q(1,2))],[[(2,a,b),(1,b,c)],[(2,b,c)]])}
words,data,eps = prepare(edges,chains)
assert eps==0 and [w[0] for w in words]==[(0,2,1),(0,2,2),(0,4,1),(1,2,2)]
assert data[1]==bytes([7]) and data[4]==bytes([136,75])
values = assign(edges,words,data)
assert values[4]==[(0,1,1/3,.75,b,c,(1.,11/15,191/255))]
assert values[2][-1]==(1,2,2/3,.25,b,c,(0.,4/15,64/255))
for intervals,changes in [([point(Q(1,3))],[[(1,a,b)]]),
                           ([point(Q(1,5)),point(Q(1,4))],[[(1,a,b)],[(1,b,c)]]),
                           ([(Q(1,5),Q(1,5)+Q(1,10**12))],[[(1,a,b)]])]:
    try:
        prepare(edges,{2:(intervals,changes)})
    except (ArithmeticError,ValueError):
        continue
    raise AssertionError('Bad probability schedule accepted')
print('PASS conditional weights, simultaneous changes, branch order and coverage')
