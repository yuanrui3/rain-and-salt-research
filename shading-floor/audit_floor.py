"""Direct scalar check with site distances evaluated independently of matrices."""
from math import dist


def oracle(fields,a,b,allowed):
    def separation(i,j):
        return max(dist(x,y) for x,y in zip(fields[i],fields[j],strict=True))
    candidates = [(max(separation(a,c),separation(b,c)),c) for c in sorted(set(allowed))]
    best,choice = min(candidates)
    return separation(a,b)/2,best,choice


def reverse_support(final,groups,canonical):
    # Reverse each simultaneous cut atomically, never count intermediate bytes.
    state = [list(pair) for pair in final]
    reached = [{canonical(*row)} for row in state]
    for _,_,changes in reversed(groups):
        affected = set()
        for k,c,j in reversed(changes):
            if state[k][c]!=j:
                raise ValueError('Raw event does not match subsequent state')
            state[k][c] = j+1
            affected.add(k)
        for k in affected:
            reached[k].add(canonical(*state[k]))
    return reached,[tuple(pair) for pair in state]
