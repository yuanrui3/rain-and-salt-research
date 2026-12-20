"""Independent decision test for paired tolerances, via boxes and matchings."""
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product


def masks(visits, tolerances, strict):
    # A feasible assignment can slide each lower face to the minimum value
    # used by that box. Keep all observations in the shifted box.
    records = [p for visit in visits for p in visit]
    axes = list(map(set,zip(*records)))
    slices = []
    for axis,values in enumerate(axes):
        options = set()
        for bottom in values:
            support = 0
            for i,p in enumerate(records):
                d = p[axis]-bottom
                limit = tolerances[axis]*2
                if d>=0 and (d<limit if axis==strict else d<=limit):
                    support |= 1<<i
            options.add(support)
        slices.append(options)
    choices = {u&v for u,v in product(*slices)}
    # Any other box may be replaced by a superset. Repeats are allowed.
    return [s for s in sorted(choices) if not any(s!=t and s&t==s for t in choices)]


def feasible(rows, tolerances, strict=None):
    """True if three fixed predictions cover all visits at the given radii.

    A strict axis requires strictly less than the specified radius.
    """
    visits = [sorted(set(row)) for row in rows]
    if (len(visits)!=5 or any(not 1<=len(v)<=3 for v in visits)
            or len(tolerances)!=2 or min(tolerances)<0 or strict not in (None,0,1)):
        raise ValueError('invalid support or tolerance')
    tests = []
    blocks = []
    offset = 0
    for visit in visits:
        bits = [1<<(offset+i) for i in range(len(visit))]
        blocks.append(sum(bits))
        offset += len(bits)
        for count in range(1,len(bits)+1):
            for part in combinations(bits,count):
                tests.append((sum(part),count))

    # Every prediction must have at least one compatible observation at
    # every visit. Hall's condition then lets us assign one distinct box
    # per observed pair and fill any remaining boxes using their neighbors.
    usable = [mask for mask in masks(visits,tolerances,strict)
              if all(mask&block for block in blocks)]
    for triple in combinations_with_replacement(usable,3):
        if all(sum(bool(mask&part) for mask in triple)>=need for part,need in tests):
            return True
    return False


def check_optima(rows, height_first, area_first):
    """Each tuple is in (height radius, area ratio radius) order."""
    rows = [tuple((Fraction(x),Fraction(y)) for x,y in row) for row in rows]
    flat = [item for row in rows for item in row]
    free = [max(axis)-min(axis) for axis in zip(*flat)]
    for k,best in enumerate((height_first, area_first)):
        if not feasible(rows,best):
            raise ArithmeticError('unattainable')
        cap = free.copy()
        cap[k] = best[k]
        if feasible(rows,cap,k):
            raise ArithmeticError('priority can improve')
        if feasible(rows,best,1-k):
            raise ArithmeticError('other channel can improve')
