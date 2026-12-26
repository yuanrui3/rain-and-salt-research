"""Find and certify a minimum set of grid splits for the no-repeat condition."""


def requirements(steps,ranks):
    previous = {}
    for i,(step,q) in enumerate(zip(steps,ranks,strict=True)):
        for key in sorted(step):
            if key in previous:
                j,left = previous[key]
                yield left+1,q,j,i,key
            previous[key] = i,q


def construct(steps,ranks,m):
    if not all(0<=q<m for q in ranks) or list(ranks)!=sorted(ranks):
        raise ValueError('Invalid grid ranks')
    points = []
    witnesses = []
    for item in requirements(steps,ranks):
        l,h,j,i,key = item
        if l>h:
            return None,item
        if not points or points[-1]<l:
            points.append(h)
            witnesses.append(item)
    return points,witnesses
