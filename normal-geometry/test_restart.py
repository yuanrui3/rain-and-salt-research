from restart import warm,crossing,first,lower_bound

a = warm(warm(2,1,2,.5),3,2,.5)
b = warm(warm(2,3,2,.5),1,2,.5)
assert a-b==.25
gap = crossing(a,-2,1,0)-crossing(b,-2,1,0)
assert gap>0 and abs(crossing(a,-2,1,1)-crossing(b,-2,1,1)-gap)<1e-15
assert first([True])==0 and first([False,True])==10 and first([False]) is None
assert lower_bound(None,10) is None and lower_bound(70,10)==30
for t in range(101):
    assert max(abs(t-70),abs(t-10))>=lower_bound(70,10)
print('Invented order gap, threshold delay, censoring and minimax bound passed.')
