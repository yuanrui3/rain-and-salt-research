"""Enumerate vector contrasts directly, including equal and reversed changes."""
from itertools import product
from joint_observation import project, vector_count


def reachable(n):
    rows = [tuple(range(n+1))]
    seen = set(rows)
    for row in rows:
        for d in (-1,1):
            out = tuple(min(n,max(0,x+d)) for x in row)
            if out not in seen:
                seen.add(out)
                rows.append(out)
    return rows


def direct(table, histories):
    return len({tuple(table[x][j]-table[row[0]][j] for x in row for j in (0,1))
                for row in histories})


count = 0
for n in range(5):
    histories = reachable(n)
    for table in product(tuple(product((0,1),repeat=2)),repeat=n+1):
        assert vector_count(table,1) == direct(table,histories)
        count += 1
assert project([(0,0),(0,1),(1,0)],1) == (0,1,3)
for bad in ([],[()],[(0,),(1,0)],[(0,-1)],[(0,2)]):
    try:
        project(bad,1)
    except ValueError:
        continue
    raise AssertionError('Invalid table accepted')
print(count,'two-channel tables matched explicit vector signatures.')

# At the byte endpoints every change in either channel is possible.
# Check all signed pairs once, including the most negative digit.
assert len({511*x+y for x,y in product(range(-255,256),repeat=2)}) == 511**2
assert 256*0+1 == 256*1-255
