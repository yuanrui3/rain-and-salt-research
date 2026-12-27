"""Reachable summaries in shifted unit-error coordinates."""
from itertools import product
from gap_chunk import join,canonical,project,extrema
from gap_packing import Index
from gap_unequal import support


def kind(x,y,n):
    return y-x,max(0,y-x,1-x),min(2,2+y-x,n+1-x)


def kinds(n):
    return {kind(x,y,n) for x,y in product(range(n+1),repeat=2) if abs(x-y)<=2}


def values(t):
    return range(t[1],t[2]+1)


def initial(types,compressed):
    if compressed:
        return {(t,canonical(l,h,l,h,0,0)) for t in types for _,l,h in [t]}
    return {(t,frozenset((x,x) for x in values(t))) for t in types}


def advance(states,types,compressed):
    out = set()
    for t,z in states:
        for u,a,b in product(types,(1,2),(1,2)):
            if compressed:
                diff = u[0]-t[0]
                link = canonical(t[1],t[2],u[1],u[2],max(-a,diff-b),min(a,diff+b))
                result = join(z,link)
            else:
                result = frozenset((x,w) for x,y in z for w in values(u)
                                   if abs(w-y)<=a and abs((w-u[0])-(y-t[0]))<=b)
            if result:
                out.add((u,result))
    return out


def as_sets(states):
    return {(t,frozenset(project(z))) for t,z in states}


def literal(length):
    strings = list(product(range(3),repeat=length))
    limits = list(product((1,2),repeat=length-1))
    bank = {(x,a):support(x,a,strings) for x in strings for a in limits}
    states = set()
    for (x,a),(y,b) in product(bank,repeat=2):
        common = bank[x,a]&bank[y,b]
        if common:
            pairs = frozenset((z[0]-x[0]+1,z[-1]-x[-1]+1) for z in common)
            assert all(0<=i<=2 and 0<=j<=2 for i,j in pairs)
            states.add((kind(x[-1],y[-1],2),pairs))
    return states


def main():
    types = kinds(2)
    for n in (2,3,16,255):
        assert kinds(n)==types
        print('cap types',n,len(types))
    print('depth new_states new_relations')
    direct = initial(types,False)
    reduced = initial(types,True)
    known = set()
    codes = set()
    index = Index(2)
    depth = 1
    while True:
        assert direct==as_sets(reduced)
        if depth<=4:
            assert direct==literal(depth)
        new = direct-known
        fresh = {index.rank(extrema(pairs)) for _,pairs in new}-codes
        print(depth,len(new),len(fresh))
        known.update(new)
        codes.update(fresh)
        if depth>=4 and not new:
            break
        direct = advance(direct,types,False)
        reduced = advance(reduced,types,True)
        depth += 1
    assert advance(known,types,False)<=known
    assert 0 not in codes
    print('nonempty_states relations_with_empty bits',len(known),len(codes)+1,len(codes).bit_length())
    print('including_two_byte_codes',len(codes).bit_length()+16)


if __name__=='__main__':
    main()
