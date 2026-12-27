from collections import deque
from pathlib import Path
from budget import count,cost,path


def step(n,table,d):
    return tuple(max(0,min(n,x+d)) for x in table)


def oracle(n):
    identity=tuple(range(n+1))
    queue=deque([identity])
    distance={identity:0}
    while queue:
        table=queue.popleft()
        for d in (-1,1):
            other=step(n,table,d)
            if other not in distance:
                distance[other]=distance[table]+1
                queue.append(other)
    return distance


def test(n):
    distances=oracle(n)
    predicted={}
    for w in range(n+1):
        for l in range(n-w+1):
            for s in range(n-w+1 if w else 1):
                target=tuple(l+min(w,max(0,x-s)) for x in range(n+1))
                assert target not in predicted
                predicted[target]=cost(n,s,l,w)
                moves=path(n,s,l,w)
                assert len(moves)==predicted[target]
                actual=tuple(range(n+1))
                for d in moves:
                    actual=step(n,actual,d)
                assert actual==target
    assert predicted==distances
    for b in range(max(distances.values())+3):
        assert count(n,b)==sum(t<=b for t in distances.values())
    return len(distances)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    note=Path(__file__).with_name('Budget.md').read_text()
    for b in (0,1,8,9,10,16,17,33,50,255,510,4000):
        k=count(255,b)
        assert f'| {b:,} | {k:,} | {(k-1).bit_length()} |' in note
    print('PASS',sum(test(n) for n in range(13)),'reachable transfers and shortest witnesses')
