"""Check support from the fit labels and direct pair-to-pair comparisons."""
from contextlib import redirect_stdout
from io import StringIO
from fractions import Fraction as F
from schedule_alias_support import HERE,PLAN,sha256,replay,cases,keys,NAMES,support,folds,np

assert __debug__ and sha256((HERE/'ScheduleAliasSupportPlan.md').read_bytes()).hexdigest()==PLAN
example = np.array([[1],[1],[2],[2],[3],[3]])
test_folds = np.array([0,0,0,1,1,2])
counts,z = support(example,test_folds,np.array([1,1,1,0,1,1]))
assert counts.tolist()==[5,4,2]
assert (z[:,:,0]!=0).tolist()==[[False,False,True,True,True,True],[False]*4+[True,True]]
with redirect_stdout(StringIO()):
    f = replay.study.inputs()[1]
assert np.array_equal(folds(),f)
archive = (HERE/'schedule-alias.txt').read_text().splitlines()[26:]
rows = iter((HERE/'schedule-alias-support.txt').read_text().splitlines()[1:])
for arm,d,b,v,scale in cases():
    x = v[:,:,2:]
    active = [not np.array_equal(a,c) for a,c in x]
    for label,k in zip(NAMES,keys(d,b),strict=True):
        full, = [r.split() for r in archive if r.startswith(arm+' '+label+' ')]
        same = (k[:,None,:]==k[None,:,:]).all(axis=2)
        repeat = [[],[],[]]
        for i in range(len(k)):
            if active[i]:
                other = [j for j in np.flatnonzero(same[i]) if j!=i]
                repeat[0].append(bool(other))
                repeat[1].append(any(active[j] for j in other))
                repeat[2].append(any(active[j] and f[i]!=f[j] for j in other))
        for rule in ['any','active']:
            row = next(rows).split()
            assert row[:3]==[arm,label,rule]
            labels = []
            for i in range(len(k)):
                reps = [j for j in np.flatnonzero(same[i]) if rule=='any' or active[j]]
                cross = any(f[j]!=f[reps[0]] for j in reps)
                labels.append(tuple(k[i]) if cross else None)
            sets = [[i for i,l in enumerate(labels) if l==tag] for tag in set(labels)]
            assert list(map(int,row[3:10]))==[sum(active),*map(sum,repeat),labels.count(None),
                                            len(sets),sum(len(g)==1 for g in sets)]
            lower = []
            for c in (0,1):
                total = sum(min(sum(x[i,t,c] for i in g) for t in (0,1)) for g in sets)
                value = F(total,164*scale)
                lower.append(value)
                assert abs(value-F(row[12+c]))<F(1,10**14)
                assert value>=F(full[6+c])-F(1,10**14)
                regret = value-F(sum(min(pair) for pair in x[:,:,c]),164*scale)
                assert abs(regret-F(row[14+c]))<F(1,10**14)
                opposed = sum(min(x[i,1,c]-x[i,0,c] for i in g)<0<
                              max(x[i,1,c]-x[i,0,c] for i in g) for g in sets)
                assert opposed==int(row[10+c])
            assert row[16:]==['bound','-'] and max(lower)>=-F(1,10**9)
assert not list(rows)
