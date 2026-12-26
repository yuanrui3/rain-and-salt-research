from fractions import Fraction as Q
from trace_capacity import cuts,bits

times = (0,10,20,30)
delays = ((0,10,Q(21,2)),(10,20))
result = cuts(10,times,delays)
assert result==[(0,[(0,0),(1,0),(1,1),(2,1)]),(Q(19,2),[(2,0)])]
assert cuts(0,times,delays)==[]
assert cuts(10,times,((31,),))==[]
for x,events in result:
    def trace(t):
        return {(k,c):sum(t+d<=v for d in values) for k,v in enumerate(times)
                for c,values in enumerate(delays)}
    left,right = trace(x),trace(x+Q(1,4))
    assert all(left[key]-right[key]==events.count(key) for key in left)
assert [bits(i) for i in (1,2,3,4,5,65536,65537)]==[0,1,2,2,3,16,17]
print('Rational trace boundaries, horizon clipping, ties and bits passed')
