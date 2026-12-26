"""Exhaustive reachable functions from clipped unit steps and halving."""
from wash_transfer import Steps, add, halve
from itertools import product

pairs = 0
for n in range(9):
    xs = tuple(range(n+1))
    operations = [(add(n,1),lambda x:min(n,x+1)),(add(n,-1),lambda x:max(0,x-1)),
                  (halve(n),lambda x:x//2)]
    seen = {xs:add(n,0)}
    todo = [xs]
    for row in todo:
        for step,op in operations:
            new = tuple(map(op,row))
            candidate = seen[row].then(step)
            assert tuple(map(candidate,xs))==new
            if new not in seen:
                seen[new] = candidate
                todo.append(new)
            assert seen[new]==candidate
    for a,b in product(seen,repeat=2):
        assert seen[a].then(seen[b])==seen[tuple(b[x] for x in a)]
        pairs += 1
    for d in range(-2*n-1,2*n+2):
        assert tuple(map(add(n,d),xs))==tuple(max(0,min(n,x+d)) for x in xs)
for invalid in [(8,1,3,2,4),(8,0,1,2,2),(8,0,2,1,3),(8,1,0,1,1)]:
    try:
        Steps(*invalid)
    except ValueError:
        continue
    raise AssertionError('Accepted invalid staircase')
print('All reachable functions through cap eight checked across',pairs,'ordered compositions.')
