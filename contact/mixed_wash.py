"""Count reachable integer transfer functions under clipped shifts and washes."""
from itertools import product

ALPHABETS = ((),(2,),(3,),(2,3))


def strides(n,ds):
    for p in range(1,n):
        k = p
        for d in ds:
            while k%d==0:
                k //= d
        if k==1:
            yield p,next((d for d in ds if p%d==0),1)


def blocks(n,ds):
    yield 1,1,n,n
    for p,d in strides(n,ds):
        for w in range(2,(n-1)//p+2):
            yield p,w,n-(w-1)*p,d


def count(n,ds):
    total,lost = n+1,0
    for _,w,t,d in blocks(n,ds):
        size = t*(n+1-w)
        if t>=d:
            total += size
        else:
            lost += size
    return total,lost


def predicted(n,ds):
    rows = {(v,)*(n+1) for v in range(n+1)}
    for p,w,t,d in blocks(n,ds):
        if t<d:
            continue
        for start,low in product(range(1,t+1),range(n+1-w)):
            rows.add(tuple(low+min(w,max(0,1+(x-start)//p)) for x in range(n+1)))
    return rows


def closure(n,ds):
    identity = tuple(range(n+1))
    todo,seen = [identity],{identity}
    transforms = [tuple(min(n,x+1) for x in identity),tuple(max(0,x-1) for x in identity)]
    transforms.extend(tuple(x//d for x in identity) for d in ds)
    while todo:
        row = todo.pop()
        for g in transforms:
            out = tuple(map(g.__getitem__,row))
            if out not in seen:
                seen.add(out)
                todo.append(out)
    return seen


def by_first(n,ds):
    todo = [1]
    first = {1:1}
    while todo:
        q = todo.pop()
        for d in ds:
            p = q*d
            if p<n:
                if p not in first:
                    todo.append(p)
                first[p] = min(d,first.get(p,d))
    total = n+1+n*n
    for p,d in first.items():
        for j in range(1,n+1):
            k = min((n-j)//p,(n-d)//p)
            total += k*n-k*(k+1)//2
    return total


def main():
    for n,ds in product(range(1,17),ALPHABETS):
        observed = closure(n,ds)
        expected = predicted(n,ds)
        assert observed==expected,(n,ds,next(iter(observed^expected)))
        assert len(expected)==count(n,ds)[0]==by_first(n,ds)
    print('PASS 64 complete finite function sets')
    assert count(255,(2,))==(12637986,128)
    print('cap divisors reachable excluded bits')
    for n,ds in product((15,31,63,127,255,1023),ALPHABETS):
        size,lost = count(n,ds)
        assert size==by_first(n,ds)
        print(n,''.join(map(str,ds)) or '-',size,lost,(size-1).bit_length())


if __name__=='__main__':
    main()
