"""One binary coordinate, including two distinguished endpoint symbols."""
from fractions import Fraction as Q
from search_weights import recover


def observe_count(bits,word):
    size=(1<<bits)-1
    assert len(word)==size
    def read(x,indices):
        if indices is None:
            return [int(x==0)]
        j=x*size-Q(1,2)
        assert j.denominator==1 and indices==(0,)
        return [word[int(j)]]
    found,loads=recover(Q(0),Q(1),bits,read)
    return found[0],{int(x*size-Q(1,2)) for x in loads}


def gaps(size,probes):
    ends=[-1]+sorted(probes)+[size]
    return [range(a+1,b) for a,b in zip(ends,ends[1:]) if b>a+1]


def audit(runs,e):
    return {j for r in runs for j in r[e::e+1]}


def witness(size,count,r):
    return tuple(int((j<count)!=(j in r)) for j in range(size))


def transitions(word):
    return sum(a!=b for a,b in zip((1,)+word,word+(0,)))


def table():
    print('bits count_of_transcripts longest_gap extra_queries_at_tolerances_0_1_3_7_15')
    for bits in (1,4,8):
        size=(1<<bits)-1
        tolerances=[e for e in (0,1,3,7,15) if e<=size]
        costs={e:set() for e in tolerances}
        lengths=set()
        for c in range(size+1):
            word=witness(size,c,range(0))
            found,seen=observe_count(bits,word)
            assert found==c and {c-1,c}-{size,-1}<=seen
            runs=gaps(size,seen)
            assert sorted(map(len,runs))==[2**i-1 for i in range(1,bits)]
            lengths.add(max(map(len,runs),default=0))
            for e in range(size+1):
                extra=audit(runs,e)
                assert len(extra)==sum(len(r)//(e+1) for r in runs)
                if e in tolerances:
                    costs[e].add(len(extra))
                    for r in gaps(size,seen|extra):
                        w=witness(size,c,r)
                        assert transitions(w)==3 and observe_count(bits,w)==(c,seen)
                        assert all(w[j]==word[j] for j in extra)
                        assert abs(sum(w)-c)==len(r)<=e
        assert len(lengths)==1 and all(len(s)==1 for s in costs.values())
        print(bits,size+1,lengths.pop(),*(s.pop() for s in costs.values()))


if __name__=='__main__':
    assert __debug__
    table()
