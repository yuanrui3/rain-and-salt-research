"""Count policies by pruning with optimistic single-channel completions."""
from schedule_fault import records,HERE,sha256

PLAN = '218bfdd0d7ddbdbea8329b37486c704a181735ea08a3e967f1c88605cbb18963'
CAP = 2_000_000


def solve(costs,fault,cap=CAP):
    n = len(costs[0])
    scale = max(v.denominator for d in costs for pair in d for v in pair)
    data = [[tuple(int(x*scale) for x in pair) for pair in d] for d in costs]
    width = [max(abs(d[i][0]-d[i][1]) for d in data) for i in range(n)]
    order = sorted((i for i in range(n) if width[i]),key=lambda i:(-width[i],i))
    m = len(order)
    lower,shock = [],[]
    for d in data:
        c = sum(min(pair) for pair in d)
        tail = [0]*(m+1)
        for j in reversed(range(m)):
            a,b = d[order[j]]
            tail[j] = max(tail[j+1],abs(a-b))
        lower.append(c)
        shock.append(tail)

    nodes = wins = rejected = unresolved = 0
    chosen = None
    def visit(j,x,y,u,v,bits):
        nonlocal nodes,wins,rejected,unresolved,chosen
        if nodes>=cap:
            unresolved += 1<<(m-j)
            return
        nodes += 1
        a = x+fault*max(u,shock[0][j])
        b = y+fault*max(v,shock[1][j])
        if max(a,b)*10**9>=-n*scale:
            rejected += 1<<(m-j)
            return
        if j==m:
            wins += 1
            if chosen is None or bits<chosen[0]:
                chosen = bits,a,b
            return
        i = order[j]
        r,t = data[0][i],data[1][i]
        for z in (0,1):
            visit(j+1,x+r[z]-min(r),y+t[z]-min(t),
                  max(u,r[1-z]-r[z]),max(v,t[1-z]-t[z]),bits|(z<<(n-1-i)))
    visit(0,*lower,0,0,0)
    assert wins+rejected+unresolved==1<<m
    if chosen is None:
        fields = ('-','-','-')
    else:
        bits,a,b = chosen
        late = [i for i in range(n) if bits&(1<<(n-1-i))]
        fields = (','.join(map(str,late)) or '-',f'{a/(n*scale):.14e}',f'{b/(n*scale):.14e}')
    return fault,m,nodes,wins,rejected,unresolved,*fields


if __name__=='__main__':
    assert __debug__ and sha256((HERE/'ScheduleFaultEdgePlan.md').read_bytes()).hexdigest()==PLAN
    name,costs,*_ = next(records())
    assert name=='endpoint'
    print('faults active nodes wins rejected unresolved late rough normal')
    for k in [0,1]:
        print(*solve(costs,k))
