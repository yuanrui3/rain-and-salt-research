"""Integral assignment with independently checkable dual witnesses."""
from fractions import Fraction


def matrix(cost):
    n = len(cost)
    if not n or any(len(row)!=n or any(type(v) is not int or not 0<=v<=4 for v in row)
                    for row in cost):
        raise ValueError('need a nonempty square of integer scores from zero through four')
    return n


def certify(cost, permutation, rows, cols):
    n = matrix(cost)
    if (len(rows)!=n or len(cols)!=n or sorted(permutation)!=list(range(n))
            or any(type(x) is not int for a in (permutation,rows,cols) for x in a)):
        raise ValueError('invalid assignment certificate')
    # Any doubly stochastic table has cost at least sum(rows)+sum(cols).
    for i,line in enumerate(cost):
        if any(rows[i]+cols[j]>v for j,v in enumerate(line)):
            raise ArithmeticError('invalid dual bound')
    total = sum(cost[i][j] for i,j in enumerate(permutation))
    if total != sum(rows)+sum(cols):
        raise ArithmeticError('unclosed primal-dual gap')
    return total


def minimum(cost):
    """Assign one additional row by shortest augmenting path on reduced costs."""
    n = matrix(cost)
    u,v = [min(row) for row in cost], [0]*n
    owner = [-1]*n
    for source in range(n):
        # Distances to columns outside the alternating tree, expressed
        # using the potentials before this augmentation.
        distance = [x-u[source]-p for x,p in zip(cost[source],v)]
        parent = [-1]*n
        visited = []
        fringe = set(range(n))
        while True:
            col = min(fringe,key=lambda j:(distance[j],owner[j]!=-1,j))
            row = owner[col]
            if row<0:
                break
            fringe.remove(col)
            visited.append(col)
            for j in fringe:
                path = distance[col]+cost[row][j]-u[row]-v[j]
                if path<distance[j]:
                    distance[j],parent[j] = path,col
        u[source] += distance[col]
        for j in visited:
            change = distance[col]-distance[j]
            u[owner[j]] += change
            v[j] -= change
        while parent[col]>=0:
            owner[col] = owner[parent[col]]
            col = parent[col]
        owner[col] = source
    chosen = [-1]*n
    for col,row in enumerate(owner):
        chosen[row] = col
    return certify(cost,chosen,u,v),chosen,u,v


def interval(lower, upper, scale=1):
    """Bounds on the infimum and supremum of the true event probability."""
    n = matrix(lower)
    if (type(scale) is not int or scale not in (1,4) or matrix(upper)!=n
            or any(a>b or b>scale for x,y in zip(lower,upper) for a,b in zip(x,y))):
        raise ValueError('inconsistent envelopes')
    out = []
    for values in (lower,upper):
        smallest = minimum(values)[0]
        complement = [[scale-x for x in row] for row in values]
        largest = scale*n-minimum(complement)[0]
        out.append((Fraction(smallest,scale*n),Fraction(largest,scale*n)))
    return tuple(zip(*out))
