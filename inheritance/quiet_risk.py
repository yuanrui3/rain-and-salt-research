"""Exact common forcing risk on previously merged neighboring states."""
from quiet_alignment import S,QUARTERS,levels
from quiet_storage import advance

TIMES = (1,3,9,18,64)


def report(check=None):
    start = sorted(set(range(1,S+1))-list(levels([0,*QUARTERS,S]))[-1])
    for shift in (0,1,2):
        goals = [0,*(g+shift for g in QUARTERS),S]
        target = S//2
        edges = [[advance(x,g) if advance(x-1,g)!=advance(x,g) else 0
                  for g in goals] for x in range(1,S+1)]
        hit = current = [int(x==target) for x in range(S+1)]
        live = [int(x!=target and x>0) for x in range(S+1)]
        den = 1
        for t in range(1,65):
            den *= 5
            def step(v):
                return [0]+[sum(v[i] for i in row) for row in edges]
            current = step(current)
            hit = step(hit)
            live = step(live)
            hit[target] = den
            live[target] = 0
            if t not in TIMES:
                continue
            totals = [sum(v[i] for i in start) for v in (hit,current,live)]
            possible = sum(hit[i]>0 for i in start)
            peak = max(hit[i] for i in start)
            if check:
                check(shift,t,start,totals,possible,peak,hit)
            values = [x/(den*len(start)) for x in totals+[totals[0]+totals[2]]]
            print(shift,t,possible,*(format(x,'.9g') for x in values+[peak/den]))


if __name__=='__main__':
    report()
