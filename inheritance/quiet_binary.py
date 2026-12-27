"""Compare endpoint-only weather with its interval relaxation."""
import quiet_range as r


def push(pieces,a,b):
    # Open on the left, closed on the right. Touching intervals join.
    merged = []
    for l,h in sorted(((3*l+g)/4,(3*h+g)/4) for l,h in pieces for g in (a,b)):
        if merged and l<=merged[-1][1]:
            merged[-1] = (merged[-1][0],max(merged[-1][1],h))
        else:
            merged.append((l,h))
    return merged


def compare(x,y,a,b):
    pieces = [(x,y)] if x<y else []
    windows = r.windows(x,y,a,b)
    for n in range(1,9):
        pieces = push(pieces,a,b)
        discrete = any(r.code(l)!=r.code(h) for l,h in pieces)
        continuous = any(i<=n and (j is None or n<=j) for i,j,_ in windows)
        yield continuous,discrete


def report(oracle=None):
    counts = [[0]*4 for _ in range(3)]
    for row in r.grid():
        x,y,a,b = row
        flags = list(compare(*row))
        if oracle:
            assert flags==oracle(*row)
        fp = sum(c and not d for c,d in flags)
        fn = sum(d and not c for c,d in flags)
        for tally,keep in zip(counts,(True,3*(y-x)>=b-a,r.code(x)==r.code(y)),strict=True):
            if keep:
                tally[0] += 1
                tally[1] += fp
                tally[2] += fn
                tally[3] += int(fp>0)
    for label,v in zip(('all','wide','agree'),counts,strict=True):
        print(label,*v)
    assert not any(v[2] for v in counts) and not counts[1][1]


if __name__=='__main__':
    report()
