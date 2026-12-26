from decimal import Decimal as D,localcontext
from fractions import Fraction as Q
from itertools import combinations
from grid_windows import make_cap,greedy
from windows_all import cap_at,partition

def fixed(xs):
    return [(Q(x),Q(x)) for x in xs]


checks = 0
with localcontext() as ctx:
    ctx.prec = 70
    for m in (2,3,5,9,17):
        for n in (1,2,5):
            # Choose rates unrelated to the cooling study.
            a,b = Q(n,3),Q(1,4)
            delays = [14400*(1+D(3*i)/(4*n*m)).ln() for i in range(m+1)]
            for count in range(5):
                for events in combinations((1,60,200,201,999,2422),count):
                    cap = make_cap(m,2500,a,b,fixed(events))
                    for x in range(m+1):
                        assert cap(x)==cap_at(2500,delays,events,x)
                        checks += 1
                    expected = partition(2500,[(delays,events)])
                    status,edges = greedy(m,[cap],m)
                    if expected is None:
                        assert status=='blocked cell'
                    else:
                        assert status=='fits' and edges==expected
assert greedy(4,[lambda x:x+1],2)==('over budget',[0,1,2])
assert greedy(4,[lambda x:x+2,lambda x:x+1],4)==('fits',[0,1,2,3,4])
for events in [[(Q(1),Q(3)),(Q(2),Q(2))],
               [(Q(1),Q(1)),(Q(2),Q(2499))]]:
    try:
        make_cap(100,2500,Q(1),Q(1,4),events)
    except ArithmeticError:
        continue
    raise AssertionError('Ambiguous enclosures accepted')
print('PASS',checks,'grid caps versus independently timed events')
