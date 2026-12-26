"""Forward canonical changes from the threshold lists, without packing floats."""
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).resolve().parents[1]/'normal-geometry'))
from effective_trace import symbol


def at_zero(times,roots):
    # A tie at zero initial heat retains the larger byte.
    initial = []
    for t in times:
        row = []
        for delays in roots:
            count = 0
            for low,high in delays:
                if high<=t:
                    count += 1
                elif low<=t:
                    raise ArithmeticError('Initial threshold unresolved')
                else:
                    break
            row.append(count)
        initial.append(row)
    return initial


def walk(initial,groups):
    state = [list(row) for row in initial]
    changes = []
    for _,_,events in groups:
        old = {k:symbol(*state[k]) for k,c,j in events}
        for k,c,j in events:
            assert state[k][c]==j+1
            state[k][c] = j
        changed = []
        for k,before in old.items():
            after = symbol(*state[k])
            assert all(a<=b for a,b in zip(after,before,strict=True))
            if after!=before:
                changed.append(k)
        changes.append(tuple(sorted(changed)))
    return changes
