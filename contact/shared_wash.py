"""Synchronized floor divisions with independent clipped additions."""
from itertools import product
from math import prod
from mixed_wash import count


def words(n,prefix=()):
    yield prefix
    for q in (2,3):
        if prod(prefix)*q<n:
            yield from words(n,prefix+(q,))


def shapes(n,word):
    p = prod(word)
    q = word[0] if word else 1
    for w in range(2,2+(n-q)//p):
        yield w,n-(w-1)*p


def base(n):
    return n+1+n*n


def classes(n):
    sizes = {}
    for word in words(n):
        v = sum((n+1-w)*starts for w,starts in shapes(n,word))
        p = prod(word)
        if v:
            sizes[p] = max(v,sizes.get(p,0))
    return sizes


def joint(n,m):
    b = base(n)
    sizes = classes(n)
    return b**m+sum((b+s)**m-b**m for s in sizes.values())


def width(x):
    return (x-1).bit_length()


def main():
    n = 255
    single = joint(n,1)
    assert count(n,(2,))[0]==12637986 and single==count(n,(2,3))[0]==19626708
    sizes = classes(n)
    print('product functions_including_common')
    print('common',base(n))
    for p,v in sorted(sizes.items()):
        print(p,base(n)+v)
    header = width(len(sizes)+1)
    local = width(base(n)+max(sizes.values()))
    print('header',header,'local',local)
    print('sites shared independent separate labeled')
    for m in (1,2,4,8,16,64):
        bits = width(joint(n,m))
        assert bits<=min(width(single**m),header+m*local)
        print(m,bits,width(single**m),m*25,header+m*local)


if __name__=='__main__':
    main()
