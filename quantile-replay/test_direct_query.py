"""Invented constants and irregular clocks only. No study input is evaluated."""
from fractions import Fraction as Q
from evaluate_queries import stream_index
from direct_query import observer
from audit_branch import precise
from probability import pack

rates = Q(7,13),Q(2,7),Q(3,4)
times = (0,149,1123,3101,5537,7215,9600)
observe = observer(rates,times)
assert set(observe.__code__.co_freevars)=={'rates','times'}
for i in range(33):
    heat = Q(i,32)
    def canonical(t):
        a,b = [precise(rates,heat,t,c) for c in (0,1)]
        return (min(240,a),b) if a>10 and b else (0,0)
    direct = tuple(map(canonical,times))
    assert observe(heat,None)==direct
    for keys in [(2,),(6,5,2),(0,4,2,4),(1,6)]:
        assert observe(heat,keys)==tuple(direct[j] for j in keys)
for x,k in [(0.,None),(Q(-1),None),(Q(1),(-1,)),(Q(1),(7,)),(Q(1),())]:
    try:
        observe(x,k)
    except ValueError:
        continue
    raise AssertionError('Bad query accepted')

keys = [(0,2,2),(0,2,4),(0,4,1),(1,3,0)]
words = [(k,None,None,None) for k in keys]
raw = {b:pack([1,0,0,1],b) for b in (1,4,8)}
mapping = stream_index(words,raw)
for b in (1,4,8):
    assert mapping[-2][b]=={0:{2:1,4:0}}
    assert mapping[-3][b]=={1:{0:1}}
    assert mapping[-4][b]=={0:{1:0}}
try:
    stream_index(words[::-1],raw)
except AssertionError:
    pass
else:
    raise AssertionError('Unsorted stream accepted')
print('PASS 33 invented trajectories, sparse coordinate queries and stream indexing')
