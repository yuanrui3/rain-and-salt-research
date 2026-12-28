"""Discriminate fixed contact histories with unknown shared calibration offsets."""
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from contact_read import records

ROOT = Path(__file__).resolve().parent
PLAN = 'dae03ad0402adeb4b78636e84967220c569e0aac253760063233488807e8fbaf'
GROUPS = ('channel','reset','frame','free')
TASKS = ('case','loss','shift')


def certificates(delta,group,r):
    """Each separation certificate needs one time or two times."""
    assert group in GROUPS and 0<=r<=10
    single = {t for t,row in enumerate(delta) if any(abs(d)>20 for d in row)}
    if group=='frame':
        single.update(t for t,row in enumerate(delta) if max(row)-min(row)>4*r)
    pairs = []
    if group in ('channel','reset'):
        for i,j in combinations(range(len(delta)),2):
            if i in single or j in single or (group=='reset' and i<6<=j):
                continue
            if any(abs(a-b)>4*r for a,b in zip(delta[i],delta[j],strict=True)):
                pairs.append((1<<i)|(1<<j))
    return tuple(1<<t for t in sorted(single))+tuple(pairs)


def solve(data,group,r,start,task):
    names,clauses = [],[]
    available = (1<<13)-(1<<start)
    for a,b in combinations(sorted(data),2):
        if data[a][0][task]==data[b][0][task]:
            continue
        names.append(a+'/'+b)
        u,v = (data[x][1]['levels'] for x in (a,b))
        delta = [tuple(i-j for i,j in zip(x,y,strict=True)) for x,y in zip(u,v,strict=True)]
        clauses.append([s for s in certificates(delta,group,r) if s&available==s])
    missed = [k for k,c in zip(names,clauses,strict=True) if not c]
    if missed:
        return len(names),len(missed),'-',0,'-',missed[0]
    clauses.sort(key=len)
    for n in range(14-start):
        wins = []
        for selected in combinations(range(start,13),n):
            mask = sum(1<<t for t in selected)
            if all(any(mask&s==s for s in c) for c in clauses):
                wins.append(selected)
        if wins:
            return len(names),0,n,len(wins),','.join(map(str,wins[0])),'-'
    raise AssertionError('full set should discriminate')


if __name__=='__main__':
    assert __debug__ and sha256((ROOT/'ContactBiasPlan.md').read_bytes()).hexdigest()==PLAN
    data = records()
    print('task group residual start pairs unresolved minimum count earliest witness')
    for task in TASKS:
        for group in GROUPS:
            for start in (0,6):
                for r in range(11):
                    print(task,group,r,start,*solve(data,group,r,start,task))
