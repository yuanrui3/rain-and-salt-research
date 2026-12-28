"""An independent search over changes from the normal-optimal assignment."""
from itertools import product
from fractions import Fraction as F
from schedule_fault_edge import HERE,records,solve,PLAN,sha256,CAP

from schedule_fault_check import reserve,boxes,PLAN as CHECK
assert sha256((HERE/"ScheduleFaultCheckPlan.md").read_bytes()).hexdigest()==CHECK
assert __debug__ and sha256((HERE/'ScheduleFaultEdgePlan.md').read_bytes()).hexdigest()==PLAN


def alternative(costs,fault,cap=CAP):
    n = len(costs[0])
    unit = 10**9*max(x.denominator for row in costs for pair in row for x in pair)
    d = [[tuple(int(v*unit) for v in p) for p in row] for row in costs]
    cutoff = -n*(unit//10**9)
    act = [i for i in range(n) if any(row[i][0]!=row[i][1] for row in d)]
    default = [int(b<a) for a,b in d[1]]
    costs0 = [sum(v[t] for v,t in zip(row,default)) for row in d]
    jumps = [[v[1-t]-v[t] for v,t in zip(row,default)] for row in d]
    order = sorted(act,key=lambda i:jumps[1][i])
    mask = [1<<(n-1-i) for i in range(n)]
    initial = sum(m for m,t in zip(mask,default) if t)
    total = nodes = 0
    witness = None
    finished = True
    def walk(start,a,b,bits):
        nonlocal total,nodes,witness,finished
        if nodes==cap:
            finished = False
            return
        nodes += 1
        if max(a,b)<cutoff:
            losses = [a,b]
            if fault:
                for j,row in enumerate(jumps):
                    shock = max((-row[i] if (bits^initial)&mask[i] else row[i]) for i in act) if act else 0
                    losses[j] += max(0,shock)
            if max(losses)<cutoff:
                total += 1
                if witness is None or bits<witness[0]:
                    witness = bits,*losses
        for j in range(start,len(order)):
            i = order[j]
            if b+jumps[1][i]>=cutoff or not finished:
                break
            walk(j+1,a+jumps[0][i],b+jumps[1][i],bits^mask[i])
    walk(0,*costs0,initial)
    if witness is not None:
        bits,x,y = witness
        witness = [','.join(str(i) for i,m in enumerate(mask) if bits&m) or '-',
                   f'{x/(unit*n):.14e}',f'{y/(unit*n):.14e}']
    return finished,nodes,total,witness


def brute(costs,k):
    n = len(costs[0])
    active = [any(a[i][0]!=a[i][1] for a in costs) for i in range(n)]
    count = 0
    for policy in product([0,1],repeat=n):
        if any(t and not keep for t,keep in zip(policy,active)):
            continue
        outcomes = [sum(row[i][p^(i==flip)] for i,p in enumerate(policy))
                    for row in costs for flip in range(-1,n if k else 0)]
        count += max(outcomes)*10**9 < -n
    return count


for j in range(12):
    toy = [[((i+j*t)%5-3,(i*t+j)%4-2) for i in range(6)] for t in (1,2)]
    for k in (0,1):
        check = alternative(toy,k)
        assert check[0] and check[2]==brute(toy,k)==solve(toy,k)[3]
        if k:
            assert reserve(toy)[2]==check[2]
        else:
            for flip in (False,True):
                assert boxes(toy,flip)[1:]==(check[2],check[2])
        assert solve(toy,k,0)[5]==2**solve(toy,k)[1]
name,d,*_ = next(records())
assert name=='endpoint'
rows = (HERE/'schedule-fault-edge.txt').read_text().splitlines()[1:]
for k,row in enumerate(rows):
    cells = row.split()
    assert cells==list(map(str,solve(d,k)))
    finished,nodes,wins,witness = alternative(d,k)
    print(k,finished,nodes,wins,witness)
    if finished:
        assert int(cells[3])<=wins<=int(cells[3])+int(cells[5])
        if not int(cells[5]):
            assert cells[6:]==witness
    # Preserve both incomplete deviation counts, never use them as totals.
    assert not finished and nodes==2_000_000 and wins==[810923,1][k]
    if k:
        assert int(cells[5])==0 and wins<=int(cells[3])
    else:
        assert int(cells[5])>0
assert len(rows)==2

checked = (HERE/'schedule-fault-check.txt').read_text().splitlines()
answer = reserve(d)
assert checked[0].split()==['reserved',*map(str,answer)]
assert list(map(str,answer[2:]))==[rows[1].split()[3],*rows[1].split()[6:]]
chosen = [int(i in set(map(int,answer[3].split(',')))) for i in range(164)]
for j,series in enumerate(d):
    worst = max(sum(pair[z^(i==bad)] for i,(pair,z) in enumerate(zip(series,chosen)))
                for bad in range(-1,164))
    assert worst < -164*F(1,10**9) and f'{float(worst/164):.14e}'==answer[4+j]
for flag in (0,1):
    result = boxes(d,flag)
    assert checked[flag+1].split()==['boxes',str(flag),*map(str,result)]
    assert result[1]<result[2]
