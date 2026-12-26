"""Count by first jump independently. Check codecs and constructive witnesses."""
from wash_width import N, blocks, starts, size, pack, unpack
from wash_transfer import Steps, add, halve


def count(strides, limited):
    total = N + 1 + N*N
    for p in strides:
        for t in range(1, N + 1):
            stop = 1 + (N - t) // p
            if limited and p == 2:
                stop = min(stop, N // 2)
            total += sum(N - w + 1 for w in range(2, stop + 1))
    return total


reachable = count([2**k for k in range(8)], True)
upper = count([2**k for k in range(8)], False)
assert 2**23 < reachable == 12637986 < upper == size == 12638114 < 2**24
cursor = 0
for p, w in blocks:
    assert starts[p, w] == cursor
    for t in (range(1, N - (w - 1)*p + 1) if w else [0]):
        for low in {0, (N-w)//2, N-w}:
            f = Steps(N, low, w, t, p)
            code = (cursor + low).to_bytes(3, 'big')
            assert pack(f) == code and unpack(code) == f
        cursor += N-w+1
        if w and (p != 2 or w <= N//2):
            width = (w-1)*p + 1
            a = add(N, 1-t).then(add(N, N-width)).then(add(N, width-N))
            # Replay the construction on every input without Steps as well.
            row = [min(N, max(0, x+1-t)+N-width)-(N-width) for x in range(N+1)]
            for _ in range(p.bit_length()-1):
                a = a.then(add(N, 1)).then(halve(N))
                row = [min(N, x+1)//2 for x in row]
            assert row[0] == 0 and row[-1] == w
            assert [i for i in range(1,N+1) if row[i] != row[i-1]] == list(range(t,t+w*p,p))
            assert a == Steps(N, 0, w, t, p)
            assert a.then(add(N, N-w)) == Steps(N, N-w, w, t, p)
for low in range(N+1):
    assert add(N, -N).then(add(N, low)) == Steps(N, low, 0, 0, 1)
assert cursor == size
for bad in (b'', bytes(4), size.to_bytes(3, 'big'), bytes([255])*3):
    try:
        unpack(bad)
    except ValueError:
        continue
    raise AssertionError('Malformed record accepted')
print('Reachable functions', reachable, 'layout size', upper, 'fixed bits', (upper-1).bit_length())


def exhaustive(n):
    # Generate functions as whole value tables, without the transfer algebra.
    todo = [tuple(range(n+1))]
    seen = set(todo)
    for row in todo:
        for image in (tuple(min(n, x+1) for x in row),
                      tuple(max(0, x-1) for x in row),
                      tuple(x//2 for x in row)):
            if image not in seen:
                todo.append(image)
                seen.add(image)
    expected = {(i,)* (n+1) for i in range(n+1)}
    for k in range(n.bit_length()):
        stride = 1 << k
        for t in range(1, n+1):
            for w in range(1, 2+(n-t)//stride):
                if stride == 2 and w > n//2:
                    continue
                curve = tuple(min(w, max(0, (x-t)//stride+1)) for x in range(n+1))
                for l in range(n-w+1):
                    expected.add(tuple(x+l for x in curve))
    assert seen == expected
    return len(seen)


for cap in (3, 7, 15, 31):
    print('Exhaustive cap', cap, 'reachable functions', exhaustive(cap))
