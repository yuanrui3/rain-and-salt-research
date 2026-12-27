"""Enumerate the full marked language by forward closure, without ramp assumptions."""
from marked import counts,build


def closure(n,step):
    start = tuple(range(n+1))
    queue = [(start,)]
    seen = set(queue)
    for state in queue:
        moves = [tuple(tuple(max(0,min(n,x+d)) for x in v) for v in state) for d in (-1,1)]
        if len(state)==1:
            moves.append((state[0],moves[int(step==1)][0]))
        for pair in moves:
            if pair not in seen:
                queue.append(pair)
                seen.add(pair)
    return {v[0] for v in queue if len(v)==1},{v for v in queue if len(v)==2}


def main():
    for n in range(13):
        singles,pairs = closure(n,1)
        expected = set()
        for response,pre,post in build(n):
            assert pre in singles and post in singles
            assert response==(tuple(post[x] for x in pre),tuple(post[min(x+1,n)] for x in pre))
            assert response not in expected
            expected.add(response)
        assert pairs==expected,(n,sorted(pairs^expected)[0])
        assert counts(n)==(len(singles),len(pairs))
        _,minus = closure(n,-1)
        assert {tuple(tuple(n-x for x in v[::-1]) for v in pair) for pair in pairs}==minus
        if n>=1:
            zeros = (0,)*(n+1)
            assert (zeros,zeros) in pairs and (zeros,(1,)*(n+1)) in pairs


if __name__=='__main__':
    main()
