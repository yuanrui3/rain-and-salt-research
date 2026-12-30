"""Integer-weight reversal test with fixed lighting and visibility."""
from itertools import product, combinations_with_replacement


def costs(weights, joint=False):
    # Outside cell 11 only the signed change matters.
    states = {(0,0) if joint else 0: 0}
    for w in weights:
        updated = {}
        for key,cost in states.items():
            for a,b in ((0,0),(1,0),(0,1),(1,1)):
                k = (key[0]+a*w,key[1]+b*w) if joint else key+(b-a)*w
                value = cost + (a != b)*w
                if k not in updated or value < updated[k]:
                    updated[k] = value
        states = updated
    return states


def bounds(groups):
    a,b,c,j = groups
    n = sum(map(sum,groups))
    A,B,C = map(costs, (a,b,c))
    out = {}
    for (x,y),v in costs(j, True).items():
        d = y-x
        if 2*x < n < 2*y and d in A and -d in B and -d in C:
            out[x,y] = v+A[d]+B[-d]+C[-d]
    return out


def direct(groups):
    # Compare all ordered pairs via precomputed margins and flip weights.
    rows = [(i//2,i%2,w) for i,g in enumerate(groups) for w in g]
    n = sum(w for l,c,w in rows)
    totals = []
    for flags in product((0,1), repeat=len(rows)):
        indices = [r for r,s in zip(rows,flags) if s]
        pairs = tuple(sum(w for l,c,w in indices if (l,c)[k] == level)
                      for k in (0,1) for level in (0,1))
        successes = sum(w for l,c,w in indices if l and c)
        totals.append((pairs,successes,sum(w for l,c,w in indices)))
    out = {}
    for i,(p,x,_) in enumerate(totals):
        for j,(q,y,_) in enumerate(totals):
            if p==q and 2*x < n < 2*y:
                mass = totals[i^j][2]
                out[x,y] = min(mass, out.get((x,y),n+1))
    return out


def check():
    count = positive = 0
    for n in range(7):
        for ids in combinations_with_replacement(range(12),n):
            groups = tuple(tuple(1+i%3 for i in ids if i//3==k) for k in range(4))
            reference = direct(groups)
            assert bounds(groups) == reference == bounds(tuple(g[::-1] for g in groups))
            count += 1
            positive += bool(reference)
    case = ((2,3),)*3 + ((1,15),)
    assert bounds(case) == direct(case) == {(15,16):16}
    assert bounds(case[:3]+((16,),)) == {}
    assert bounds(((1,),)*3+((1,3),)) == {(3,4):4}
    print('PASS fixed cells',count,positive)


if __name__ == '__main__':
    check()
