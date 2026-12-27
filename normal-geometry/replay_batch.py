"""Exact alignment-averaged distinct lines per cyclic batch."""
from replay_locality import BASE,N,encode,collect,oracle,expected
from itertools import pairwise
from math import gcd


def numerator(addresses,line):
    if not addresses:
        return 0
    return line+sum(min(line,y-x) for x,y in pairwise(sorted(addresses)))


def enumerate_phases(addresses,line):
    return sum(len({(x+k)//line for x in addresses}) for k in range(line))


def score(groups,step,k):
    result = []
    for start in range(N):
        union = set().union(*(groups[(start+i*step)%N] for i in range(k)))
        num = numerator(union,64)
        if k==1 or start in (0,1,81,163):
            assert num==enumerate_phases(union,64)
        result.append(num)
    if k==N:
        assert len(set(result))==1
    return result


def main():
    for mask in range(1024):
        addresses = {x for x in range(10) if mask>>x&1}
        for line in range(1,9):
            assert numerator(addresses,line)==enumerate_phases(addresses,line)
    rows = collect()
    raw = encode([rows['own',k][0] for k in ('main','both')],13,4)
    counts = oracle([raw[j:j+21] for j in range(BASE,len(raw),21)])
    methods = {'raw':[set(range(j,j+21)) for j in range(BASE,len(raw),21)]}
    for b in (0,1,2,4,8):
        methods[f'block{b}' if b else 'separate'] = [expected(counts,i,b) for i in range(N)]
    print('step batch format line_sum_over_starts_and_phases mean minimum maximum')
    sweep = {}
    for step in (1,37):
        assert gcd(step,N)==1
        for k in (1,4,16,64,N):
            for name,groups in methods.items():
                nums = score(groups,step,k)
                if k==N:
                    assert nums==sweep.setdefault(name,nums)
                print(step,k,name,sum(nums),f'{sum(nums)/(N*64):.5f}',f'{min(nums)/64:.5f}',f'{max(nums)/64:.5f}')


if __name__=='__main__':
    main()
