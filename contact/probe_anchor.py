"""All fixed calibration subsets at a persistent but uncertain site."""
from itertools import combinations,product
import numpy as np
from probe_label import graph,regions,fields,rounded

N = 17
ALL = (1<<N)-1


def solve(q,groups):
    adj,_ = graph(q,groups,1)
    edges = sorted((s,t) for s,row in enumerate(adj) for t in row if s<t)
    freq = np.zeros(ALL+1,dtype=np.int64)
    masks = [0]*N
    unavoidable = []
    for k,(s,t) in enumerate(edges):
        bits = 0
        for i in range(N):
            if abs(q[s][i]-q[t][i])>2:
                bits |= 1<<i
                masks[i] |= 1<<k
        freq[bits] += 1
        if not bits:
            unavoidable.append((s,t))
    for i in range(N):
        view = freq.reshape(-1,2,1<<i)
        view[:,1] += view[:,0]
    assert freq[0]==len(unavoidable) and freq[ALL]==len(edges)
    if unavoidable:
        s,t = unavoidable[0]
        i,j = next((a,b) for a,b in product(range(N),repeat=2) if a!=b and abs(q[s][a]-q[t][b])<=2)
        print('witness',s,t,i,j,q[s][i],q[t][j],(q[s][i]+q[t][j])//2)
    else:
        print('witness none')
    best = None
    for k in range(N+1):
        low,count = len(edges)+1,0
        for subset in combinations(range(N),k):
            covered = selection = 0
            for i in subset:
                selection |= 1<<i
                covered |= masks[i]
            residual = len(edges)-covered.bit_count()
            assert freq[ALL^selection]==residual
            if residual<low:
                low,count,first = residual,0,subset
            if residual==low:
                count += 1
        print(k,low,count,','.join(map(str,first)) or '-')
        if best is None and low==len(unavoidable):
            best = first
    # Exhaust the joint calibration and unknown-level measurement boxes.
    remaining = set()
    for group in groups:
        for s,t in product(group,repeat=2):
            if any(max(q[s][i]-1,q[t][i]-1)>min(q[s][i]+1,q[t][i]+1) for i in best):
                continue
            for a,b in combinations(range(N),2):
                if max(0,q[s][a]-1,q[t][b]-1)<=min(255,q[s][a]+1,q[t][b]+1):
                    remaining.add(tuple(sorted((s,t))))
    assert remaining==set(unavoidable)
    print('first_size',len(best),'residual',len(remaining))


def main():
    groups = regions()['near']
    for mode in ('neural','reference','base'):
        print(mode,'size unresolved ties first')
        solve(rounded(fields(mode)[0],8)[0].tolist(),groups)


if __name__=='__main__':
    main()
