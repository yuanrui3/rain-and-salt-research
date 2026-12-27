"""Check a disjoint tie convention and trace the original size failure."""
from itertools import product
from collections import defaultdict
from gap_tail import stream,PRIORS,cases,audit


def trace(x,y):
    for length in range(1,len(x)+1):
        groups = defaultdict(set)
        for z in product(range(5),repeat=length):
            a,b = [[v-u for v,u in zip(z,w)] for w in (x,y)]
            if any(max(map(abs,s))>1 or any(abs(i-j)>1 for i,j in zip(s,s[1:])) for s in (a,b)):
                continue
            k = 0
            tags = [None,None]
            for i in range(length):
                change = (a[i]==0)-(b[i]==0)
                for m in range(2):
                    if tags[m] is not None:
                        continue
                    left = len(x)-1-i
                    possible = [k]
                    if left and m:
                        possible = [k+change]
                        left -= 1
                    for _ in range(left):
                        possible = [t+j for t in possible for j in (-1,0,1)]
                    if min(possible)>=0:
                        tags[m] = 'p'
                    elif max(possible)<=0:
                        tags[m] = 'q'
                if i+1<length:
                    k += change
            groups[a[-1],b[-1],k].add(tuple(tags))
        sizes = [len(groups)]
        for m in range(2):
            sizes.append(len({(u,v,t[m] or k) for (u,v,k),items in groups.items() for t in items}))
        assert sizes==[stream(x,y,m,PRIORS[0])[2][length-1] for m in range(3)]
        for key,items in sorted(groups.items()):
            if len(items)>1:
                print('split',length,*key,sorted(map(str,items)))


def check(x,y,small=True):
    if small:
        _,n,risks,_ = audit(x,y)
    for i,p in enumerate(PRIORS):
        base = stream(x,y,0,p)
        if small:
            assert base[:2]==(n,risks[i])
        runs = [stream(x,y,m,p,strict) for strict in (False,True) for m in (1,2)]
        assert all(r[:2]==base[:2] for r in runs)
        sizes = [base[2]]+[r[2] for r in runs]
        counts = [0]*4
        for u,s,t,a,b in zip(*sizes,strict=True):
            assert u>=a>=b
            for j,flag in enumerate((s>u,t>s,a>s,b>t)):
                counts[j] += flag
        yield sizes,counts


def main():
    signals = list(product(range(1,4),repeat=4))
    first = None
    totals = [[0]*10 for _ in PRIORS]
    def summary(s,c):
        return [*c,*(max(row) for row in (s[0],s[3],s[4])),*(sum(row) for row in (s[0],s[3],s[4]))]
    for x,y in product(signals,repeat=2):
        for i,(s,c) in enumerate(check(x,y)):
            if first is None and any(c[:2]):
                first = x,y
                print('first',x,y,PRIORS[i],*s)
                trace(x,y)
            for j,v in enumerate(summary(s,c)):
                totals[i][j] = max(totals[i][j],v) if 4<=j<7 else totals[i][j]+v
    print('case prior old_simple_over_base old_tight_over_simple new_simple_larger new_tight_larger new_peaks new_sums')
    for p,row in zip(PRIORS,totals,strict=True):
        print('all4',p,*row)
    for mode in ('neural','reference'):
        for seed,s,t,i,j,q in cases(mode):
            runs = check(q[s].tolist()+[int(q[s,i])],q[t].tolist()+[int(q[t,j])])
            for p,(sizes,c) in zip(PRIORS,runs,strict=True):
                print(mode+str(seed),p,*summary(sizes,c))
    for n in (8,16,32,64,128):
        for p,(s,c) in zip(PRIORS,check([1]*n,[2]*n,False),strict=True):
            print(n,p,*summary(s,c))


if __name__=='__main__':
    main()
