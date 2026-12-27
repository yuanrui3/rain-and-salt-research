"""Exhaust the pre- and post-marker shift graphs independently."""
from marked_both import total,witnesses,reflect,counts
from test_marked import closure


def graph(n):
    def shift(row,d):
        return tuple(max(0,min(n,x+d)) for x in row)
    queue = [(tuple(range(n+1)),)]
    found = set(queue)
    for state in queue:
        moves = [tuple(shift(row,d) for row in state) for d in (-1,1)]
        if len(state)==1:
            moves.append((moves[0][0],state[0],moves[1][0]))
        for item in moves:
            if item not in found:
                found.add(item)
                queue.append(item)
    return {s for s in found if len(s)==3}


def main():
    for n in range(11):
        singles,plus = closure(n,1)
        full = graph(n)
        built = set()
        for p,s in witnesses(n):
            assert p in singles and s in singles
            triple = tuple(tuple(s[min(n,max(0,x+d))] for x in p) for d in (-1,0,1))
            assert triple not in built,(n,triple,p,s)
            built.add(triple)
        assert full==built,(n,sorted(full^built)[0])
        assert len(full)==total(n),(n,len(full),total(n))
        assert {t[1:] for t in full}==plus and len(plus)==counts(n)[1]
        assert {tuple(reflect(n,v) for v in t[::-1]) for t in full}==full
        if n:
            top = (n,)*(n+1)
            assert (top,top,top) in full and ((n-1,)*(n+1),top,top) in full


if __name__=='__main__':
    main()
