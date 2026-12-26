from math import nextafter
from heat_material import reconstruct,verdict

for n in (1,2,3,16,256,45247):
    assert reconstruct(0.,n)==(0,.5/n)
    assert reconstruct(1.,n)==(n-1,(n-.5)/n)
    for j in range(n):
        assert reconstruct((j+.5)/n,n)==(j,(j+.5)/n)
assert reconstruct(nextafter(.5,0.),16)[0]==7
assert reconstruct(.5,16)[0]==8
assert reconstruct(1./3,3)[0]==0
assert reconstruct(nextafter(1./3,1.),3)[0]==1
assert verdict([.25,.5],1.)==(.5,'below')
assert verdict([1.,0.],1.)==(1.,'unresolved')
assert verdict([2.,0.],1.)==(2.,'above')
for call in (lambda:reconstruct(-.1,2),lambda:reconstruct(.2,0),lambda:verdict([0.,0.],0.)):
    try:
        call()
    except ValueError:
        continue
    raise AssertionError('Bad input accepted')
print('All midpoint codes, ties, binary64 boundaries and floor decisions passed')
