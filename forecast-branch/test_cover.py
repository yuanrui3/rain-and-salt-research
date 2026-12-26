"""Compare greedy counts against unrestricted subsets of reachable centers."""
from itertools import product
from cover import greedy,packing
from audit_cover import verify


def brute(path,branches,r,common):
    # Build explicit traces of monotone integer coordinates.
    keys = sorted(set().union(*path))
    current = {k:0 for k in keys}
    states = [current.copy()]
    for events in path:
        for k in events:
            current[k] += 1
        states.append(current.copy())
    count = len(states)
    targets = (1<<count)-1
    def masks(branch):
        labels = [key for key in keys if key[0]==branch]
        return [sum(1<<i for i,state in enumerate(states)
                    if sum(state[k]!=center[k] for k in labels)<=r) for center in states]
    by_branch = [masks(b) for b in branches]
    choices = zip(*by_branch,strict=True) if common else product(*by_branch)
    possible = set()
    for selection in choices:
        bits = targets
        for word in selection:
            bits &= word
        possible.add(bits)
    covered = {0}
    for step in range(1,count+1):
        covered = {v|w for v in covered for w in possible}
        if targets in covered:
            return step
    raise AssertionError('Missing singleton cover')


a,b,c,d = (0,0),(0,1),(1,0),(1,1)
# Branch 0 needs a center after the third edge, branch 1 before the second.
example = [{c},{d},{a},{b}]
assert len(greedy(example,(0,1),1,False))==1
assert len(greedy(example,(0,1),1,True))==2
n = 0
for length in range(5):
    for path in product(({a},{b},{c},{d},{a,c},{a,b}),repeat=length):
        for r in (0,1,2):
            lo = len(packing(path,(0,1),r))
            sizes = []
            for common in (False,True):
                blocks = greedy(path,(0,1),r,common)
                verify(path,(0,1),r,common,blocks,packing(path,(0,1),r))
                size = len(blocks)
                assert size==brute(path,(0,1),r,common)
                sizes.append(size)
            assert lo<=sizes[0]<=sizes[1]
            n += 1
print(n,'two-branch path and radius combinations verified by direct set cover')

# Irregular three-branch paths include transitions with several coordinates
# in the same branch and cases where a branch never changes.
options = ({(0,1),(2,0)},{(1,0),(2,1)},{(0,2),(0,3)},{(1,1)})
for path in product(options,repeat=3):
    for r in (0,1,2):
        for branches in ((0,),(1,),(2,),(0,1,2)):
            selected = packing(path,branches,r)
            for common in (True,False):
                blocks = greedy(path,branches,r,common)
                verify(path,branches,r,common,blocks,selected)
                assert len(blocks)==brute(path,branches,r,common)
for blocks,picks in [([(0,(1,1),4)],[0]), ([(0,(3,1),4)],[0,1])]:
    try:
        verify(example,(0,1),1,False,blocks,picks)
    except AssertionError:
        continue
    raise AssertionError('Corrupted certificate accepted')
print('Single and triple branch checks and invalid certificates passed')
