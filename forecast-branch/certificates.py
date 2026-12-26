"""Run the independently checked partitions and covers for all three radii."""
from audit_cover import verify
from cover import greedy,packing
from joint import combine,project


def solve(path,branches):
    answers = []
    for r in range(3):
        selected = packing(path,branches,r)
        sizes = []
        for common in (False,True):
            blocks = greedy(path,branches,r,common)
            verify(path,branches,r,common,blocks,selected)
            sizes.append(len(blocks))
            del blocks
        assert len(selected)<=sizes[0]<=sizes[1]
        answers.append((len(selected),*sizes))
    return answers


def certificates(chains):
    path,shared = combine(chains)
    singles = []
    for b,chain in enumerate(chains):
        projected = project(path,b)
        assert len(projected)==len(chain)
        for event,(_,_,times) in zip(projected,chain,strict=True):
            assert event=={(b,k) for k in times}
        counts = solve(projected,(b,))
        assert all(x==y for _,x,y in counts)
        singles.append([(lo,x) for lo,x,y in counts])
        del projected
    joint = solve(path,tuple(range(len(chains))))
    return len(path)+1,shared,singles,joint
