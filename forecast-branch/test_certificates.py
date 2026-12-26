from fractions import Fraction as Q
from certificates import certificates


def cuts(*steps):
    return [(Q(i,10),Q(i,10),[k]) for i,k in steps]


a = cuts((3,1),(4,2))
b = cuts((1,1),(2,2))
n,shared,singles,joint = certificates([a,b,[]])
assert n==5 and shared==0
assert singles==[[(3,3),(1,1),(1,1)]]*2+[[(1,1)]*3]
assert joint==[(5,5,5),(1,1,2),(1,1,1)]

# Repeated indices can make the packing lower bound strict.
loop = cuts((1,0),(2,1),(3,0))
n,shared,singles,joint = certificates([loop,loop,loop])
assert n==4 and shared==3
assert joint[1]==(1,2,2)
assert singles[0][1]==(1,2)
print('PASS joint and projected certificates, strict packing gap, silent forecast')
