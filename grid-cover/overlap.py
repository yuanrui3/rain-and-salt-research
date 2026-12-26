"""Exact cost if no cut can be an endpoint but each class has interior choices."""


def interior_cover(n,last):
    if n==0:
        return [(0,0,0)]
    blocks = []
    i = 0
    while i<n:
        center = last(i)
        end = last(center)
        if end==i:
            return None
        if not i<=center<=end<=n:
            raise ValueError('Inconsistent reach')
        blocks.append((i,center,end))
        i = end
    return blocks
