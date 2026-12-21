"""Reconstruct masks by combinations, without the recurrence used in scoring."""
from itertools import combinations
from fractions import Fraction as F
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent


def verify(paths,scale,margin,rows):
    n = len(paths[0])
    assert len(rows)==n+1
    for size,(k,count,low,high,pos,neg,decision) in enumerate(rows):
        assert (size,comb(n,size))==(k,count)
        first = second = smallest = largest = None
        tested = 0
        for chosen in combinations(range(n),size):
            mask = sum(2**j for j in chosen)
            values = [sum(pair[j in chosen] for j,pair in enumerate(path)) for path in paths]
            a,b = min(values),max(values)
            if smallest is None or a<smallest:
                smallest = a
            if largest is None or b>largest:
                largest = b
            if a>scale*margin and (first is None or mask<first):
                first = mask
            if b< -scale*margin and (second is None or mask<second):
                second = mask
            tested += 1
        assert count==tested and (first,second)==(pos,neg)
        assert (low+margin)*scale==smallest and (high-margin)*scale==largest
        if low>0:
            assert decision=='positive' and neg is None and pos==2**k-1
        elif high<0:
            assert decision=='negative' and pos is None and neg==2**k-1
        elif None not in (first,second):
            assert decision=='mixed'
        else:
            assert decision=='unresolved'


def unpack(text):
    it = iter(text.splitlines())
    result = {}
    for frost in ('byte','continuous'):
        for group in ('all','omit30'):
            title,a,b,s = next(it).split()
            assert (title,a,b)==('case',frost,group)
            scale = int(s)
            assert scale==2**161*16*(164 if b=='all' else 163)
            paths = [[],[]]
            for p in range(2):
                for j in range(16):
                    name,h,i,x,y = next(it).split()
                    assert (name,int(h),int(i))==('site',p,j)
                    paths[p].append((int(x),int(y)))
            rows = []
            for _ in range(17):
                name,k,n,x,y,u,v,d = next(it).split()
                assert name=='range'
                pos,neg = [None if z=='-' else int(z) for z in (u,v)]
                rows.append((int(k),int(n),F(x),F(y),pos,neg,d))
            verify(paths,scale,F(224,2**80),rows)
            result[frost,group] = rows
    assert next(it,None) is None
    return result


if __name__=='__main__':
    assert len(unpack((HERE/'assign.txt').read_text()))==4
    print('PASS all masks, endpoints, strict decisions and first shared witnesses')
