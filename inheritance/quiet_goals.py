"""Which binary decision classes survive an expanded forcing alphabet?"""
from quiet_storage import advance
from quiet_future import refine


def partition(s,goals):
    successors = [[advance(i,g) for g in goals] for i in range(s+1)]
    labels = [int(i>=s//2) for i in range(s+1)]
    while True:
        yield labels
        ids = {}
        nxt = []
        for i,row in enumerate(successors):
            key = (labels[i],*(labels[v] for v in row))
            nxt.append(ids.setdefault(key,len(ids)))
        if nxt==labels:
            return
        labels = nxt


def failures(binary,goals,s):
    now,later = {},{}
    for x in range(s):
        if binary[x]!=binary[x+1]:
            continue
        for g in goals[1:-1]:
            a,b = advance(x,g),advance(x+1,g)
            if a<s//2<=b:
                now.setdefault(binary[x],(x,x+1,g))
            if binary[a]!=binary[b]:
                later.setdefault(binary[x],(x,x+1,g))
    return now,later


def report(verify=None):
    for b in (3,12):
        s = 1<<b
        binary = list(refine(b))[-1]
        for d in (2,4,8):
            goals = list(range(0,s+1,s//d))
            levels = list(partition(s,goals))
            bad = failures(binary,goals,s)
            n = levels[-1][-1]+1
            bits = (n-1).bit_length()
            cost = 2+len(goals)*n*(1 if n<=256 else 2)
            if verify:
                verify(s,binary,goals,levels,bad,bits,cost)
            print(b,d,n,len(levels)-1,bits,cost,*map(len,bad))
            for subset in bad:
                print('witness',*min(subset.values(),default=('none',)))
            for m in (4096,65536):
                print(m,m*(b+1)//8,m*bits//8+cost)


if __name__=='__main__':
    report()
