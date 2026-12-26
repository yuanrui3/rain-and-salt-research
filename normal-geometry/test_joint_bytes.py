"""Count by frost threshold first, then exhibit every admissible pair."""
from fractions import Fraction as F
from joint_bytes import coverage,edges,frost,pack,starts,unpack

# Integer grid i / D in millimetres. Clear denominators in the two
# smoothstep inequalities and search from the frost side.
D = 2**36


def reaches(i,k):
    a,b = 5*i,8*D
    return 867*a*a*(3*b-2*a) >= (4*k-2)*b**3


def gate(i):
    a,b = min(4*i,5*D),5*D
    return (510*a*a*(3*b-2*a)+b**3)//(2*b**3)


def first(k):
    if not k:
        return 0
    lo,hi = 0,8*D//5
    assert not reaches(lo,k) and reaches(hi,k)
    while hi-lo>1:
        m = (lo+hi)//2
        if reaches(m,k):
            hi = m
        else:
            lo = m
    assert gate(lo)==gate(hi)
    return gate(hi)


eligible = {(j,k) for k in range(218) for j in range(first(k),256)}
assert len(eligible)==starts[-1]==20289
for rank,pair in enumerate(sorted(eligible)):
    j,k = pair
    assert unpack(rank)==pair and pack(j,k)==rank
    x = edges[j][0]
    t = 5*x/8
    maximum = F(867,4)*t*t*(3-2*t)
    r = min(1,F(k)/maximum)
    assert 0<=r<=1 and coverage(x)==j and frost(x,r)==k
for invalid in (-1,20289,32767):
    try:
        unpack(invalid)
    except ValueError:
        continue
    raise AssertionError('Invalid rank accepted')
for j in range(256):
    try:
        pack(j,starts[j+1]-starts[j])
    except ValueError:
        continue
    raise AssertionError('Excess frost accepted')
assert (len(eligible)-1).bit_length()==15
assert (len(eligible)**4-1).bit_length()==58
print('Both counts, all 20289 witnesses and round trips passed.')
