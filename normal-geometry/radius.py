"""Construct a cover and a separated subset of a monotone sequence path."""
def reach(changes,start,r):
    touched = set()
    i = start
    while i<len(changes) and len(touched|changes[i])<=r:
        touched.update(changes[i])
        i += 1
    return i


def cover(changes,r):
    blocks = []
    i = 0
    while i<=len(changes):
        j = reach(changes,i,r)
        k = reach(changes,j,r)
        blocks.append((i,j,k))
        i = k+1
    return blocks


def packing(changes,r):
    selected = []
    i = 0
    while i<=len(changes):
        selected.append(i)
        i = reach(changes,i,2*r)+1
    return selected
