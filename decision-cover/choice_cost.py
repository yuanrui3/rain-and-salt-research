"""Synthetic choice sensitivity. Costs are integer weights before normalization."""
from bisect import bisect_left, bisect_right
from fractions import Fraction


def group(weights, prefixes, flags):
    if len(weights) != len(prefixes) or len(weights) != len(flags):
        raise ValueError('unaligned member data')
    blocks = {}
    for key,weight,flag in zip(prefixes, weights, flags):
        if type(flag) is not bool:
            raise ValueError('need binary observations')
        old,total = blocks.get(key, (flag,0))
        if old != flag:
            raise ValueError('same input with conflicting predictions')
        blocks[key] = flag,total+weight
    return tuple(blocks.values())


def reachable(row, desired):
    current = sum(w for bit,w in row if bit)
    edits = {0}
    for bit,w in row:
        if bit != desired:
            edits |= {c+w for c in edits}
    return [(current+(cost if desired else -cost),cost) for cost in sorted(edits)]


def minimum(weights, records, *, rounded=True):
    """Rows in decreasing tie priority, each (prefix keys, binary successes).

    Return minimum cost to force home, then each row, in that order.
    Use only small integer-weight examples. Subset counts can grow exponentially.
    """
    if not weights or any(type(w) is not int or w < 1 for w in weights):
        raise ValueError('positive integer weights required')
    rows = [group(weights,*r) for r in records]
    total = sum(weights)
    def score(s):
        p = Fraction(s,total)
        return float(p) if rounded else p
    def options(row, up):
        return [(score(s),c) for s,c in reachable(row,up)]
    down = [options(row,False) for row in rows]
    negative = [[-p for p,c in opts] for opts in down]
    answer = [sum(next(c for p,c in opts if p <= .5) for opts in down)]
    for i,row in enumerate(rows):
        def cost(p,initial):
            # Rival probabilities decrease as removal cost grows. A higher
            # priority rival must fall strictly below p, even on a plateau.
            total_cost = initial
            for j,opts in enumerate(down):
                if j != i:
                    search = bisect_right if j < i else bisect_left
                    total_cost += opts[search(negative[j],-p)][1]
            return total_cost
        answer.append(min(cost(p,c) for p,c in options(row,True) if p > .5))
    return tuple(answer)
