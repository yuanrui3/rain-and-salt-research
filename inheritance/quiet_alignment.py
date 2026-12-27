"""Sensitivity of distinguishable starts to shifts in allowed integer goals."""
from itertools import product

S = 4096
QUARTERS = (1024,2048,3072)


def choices():
    for d in range(-4,5):
        yield 'together',str(d),[0,*(v+d for v in QUARTERS),S]
    for shifts in product((-1,0,1),repeat=3):
        yield 'separate',','.join(map(str,shifts)),[0,*(v+d for v,d in zip(QUARTERS,shifts)),S]
    for offsets in [(0,1),(-1,0,1)]:
        yield 'union',str(len(offsets)),[0,*(v+d for v in QUARTERS for d in offsets),S]
    yield 'full','all',None


def threshold(k):
    return 4*k-2+k%2


def levels(goals):
    seen = {S//2}
    while True:
        yield seen
        if goals is None:
            low = max(1,(threshold(min(seen))-S+2)//3)
            high = min(S,(threshold(max(seen))+2)//3)
            assert len(seen)==max(seen)-min(seen)+1
            new = set(range(low,high+1))|seen
        else:
            new = seen|{j for k in seen for g in goals if 1<=(j:=(threshold(k)-g+2)//3)<=S}
        if new==seen:
            break
        seen = new


def report(check=None):
    base = list(levels([0,*QUARTERS,S]))[-1]
    for name,key,goals in choices():
        history = list(levels(goals))
        if check:
            check(goals,history)
        end = history[-1]
        print(name,key,len(end)+1,len(history)-1,len(base-end),len(end-base),len(end).bit_length())


if __name__=='__main__':
    report()
