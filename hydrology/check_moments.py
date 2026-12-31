"""Small algebra checks. Rational stand-ins test identities independent of rounding."""
from fractions import Fraction as F
from math import exp,expm1

assert __debug__
r,s = F(7,8),F(99,100)
v = (1,-1-r-s,r+s+r*s,-r*s)
assert sum(v)==0 and max(map(abs,v))<3
rows = [(x**3,x*x,x,1) for x in (1,r,s)]
assert all(sum(a*b for a,b in zip(row,v))==0 for row in rows)
# Direct determinant of the final three columns.
det = (r-s)-(r*r-s*s)+(r*r*s-s*s*r)
assert det==(1-r)*(1-s)*(r-s)!=0
def combine(A,B):
    x,y=A
    z,w=B
    return x*z,z*y+w
A,B,C,Z = (r,F(2)),(s,F(3)),(r*s,F(4)),(1,0)
assert combine(A,Z)==combine(Z,A)==A
assert combine(combine(A,B),C)==combine(A,combine(B,C))
# Independent check at the actual root locations.
r,s = exp(-6/48),exp(-6/840)
v = (1,-1-r-s,r+s+r*s,-r*s)
assert all(abs(((v[0]*x+v[1])*x+v[2])*x+v[3])<1e-14 for x in (1,r,s))
assert 1.4 < -12*expm1(-6/48) < 1.5
print('PASS determinant, four-bin null vector and composition identities')
