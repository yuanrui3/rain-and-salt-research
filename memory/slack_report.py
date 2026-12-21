"""Validate each objective, common witness and pooled denominator."""
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = ('upper','middle','count_min','count_max','cost_min','cost_max')


def parse(lines):
    assert len(lines)==35
    folds,rows,paths,pooled = {},{},{},{}
    for f in range(4):
        tag,j,*info = lines[7*f].split()
        assert (tag,int(j))==('fold',f)
        size,ok,ties,extra = map(int,info)
        assert ok==int(size<=31) and 0<=ties<=256 and extra>=0
        folds[f] = size,ties,extra
        for i,name in enumerate(NAMES):
            tag,j,rule,*data,path = lines[7*f+i+1].split()
            assert (tag,int(j),rule)==('score',f,name)
            values = tuple(F(v) for v in data)
            changes,c2,w2,c10,w10,total,mean = values
            assert all(n.denominator==1 for n in (changes,c2,c10,total))
            assert 0<=c2<=128 and 0<=c10<=128 and 0<=changes<=256
            assert total==c2+c10 and mean==(w2+w10)/2 and 0<=w2<=c2/128 and 0<=w10<=c10/128
            cuts = [] if path=='-' else list(map(int,path.split(',')))
            assert cuts==sorted(set(cuts)) and len(cuts)==size
            assert all(0<x<=65536 for x in cuts)
            rows[f,name],paths[f,name] = values,cuts
        assert ties+extra==rows[f,'count_min'][5]
        for field,obj in [(5,'count'),(6,'cost')]:
            scores = [rows[f,n][field] for n in NAMES]
            assert rows[f,obj+'_min'][field]==min(scores)
            assert rows[f,obj+'_max'][field]==max(scores)
    for i,name in enumerate(NAMES):
        tag,n,*data = lines[28+i].split()
        assert (tag,n)==('pooled',name)
        pooled[name] = tuple(F(v) for v in data)
        assert pooled[name]==tuple(sum(rows[f,name][j] for f in range(4))/(4 if j in (2,4,6) else 1)
                                   for j in range(7))
    tag,size,decision = lines[34].split()
    diff = pooled['cost_max'][6]-pooled['cost_min'][6]
    assert tag=='difference' and F(size)==diff
    assert decision==('reject' if diff>F(1,10**12) else 'retain')
    return folds,rows,paths,pooled,decision


def audit(nights,endpoints,result):
    folds,rows,paths,_,_ = result
    def tick(x):
        a,b = x.as_integer_ratio()
        return (131072*a+b)//(2*b)
    data = [tuple(tuple(map(tick,h)) for h in pair) for pair in nights]
    for f in range(4):
        excluded = [16*i+4*f+j for i in range(32) for j in range(4)]
        observed = [data[i] for i in range(512) if i not in excluded]
        occupied = sorted({v for pair in observed for h in pair for v in h})
        upper = paths[f,'upper']
        intervals = [(occupied[occupied.index(k)-1]+1,k) for k in upper]
        assert paths[f,'middle']==[(lo+hi)//2 for lo,hi in intervals]
        assert folds[f][1]==sum(data[i][0][j]==data[i][1][j] for i in excluded for j in (0,1))
        for n in NAMES:
            cuts = paths[f,n]
            assert all(lo<=k<=hi for (lo,hi),k in zip(intervals,cuts,strict=True))
            def label(x):
                return sum(k<=x for k in cuts)
            changes = sum(label(a)!=label(b) for i in excluded for a,b in data[i])
            assert changes==rows[f,n][0]
            for j in (0,1):
                hits = [i for i in excluded if label(data[i][0][j])==label(data[i][1][j])]
                def weight(i):
                    a,b = endpoints[j][i]
                    return abs((F(a[0])-F(b[0]))-(F(a[1])-F(b[1])))/2
                assert rows[f,n][1+2*j]==len(hits)
                assert rows[f,n][2+2*j]==sum(map(weight,hits),F(0))/128


def report(result):
    folds,rows,paths,pooled,decision = result
    lo,hi = pooled['cost_min'][6],pooled['cost_max'][6]
    c,d = pooled['count_min'][5],pooled['count_max'][5]
    ties = sum(v[1] for v in folds.values())
    passed = sum(v[0]<=31 for v in folds.values())
    message = 'We rejected invariance.' if decision=='reject' else 'We did not reject invariance.'
    groups = ['| Fold | Cuts | Grid ties | Extra at count minimum |',
              '|---|---:|---:|---:|']
    for f,(size,forced,extra) in folds.items():
        groups.append(f'| {f} | {size} | {forced} | {extra} |')
    table = ['| Fold | Rule | Changes | 2 s pairs | 2 s bound | 10 s pairs | 10 s bound | Pairs | Mean bound |',
             '|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for f in ('All',0,1,2,3):
        for n in NAMES:
            values = pooled[n] if f=='All' else rows[f,n]
            cells = [str(v) if j in (0,1,3,5) else f'{float(v):.9g}' for j,v in enumerate(values)]
            table.append(f'| {f} | {n.replace("_"," ")} | '+' | '.join(cells)+' |')
    return f"""# What can change without changing a single fitting label?

**{message}** Moving cuts within gaps between fitting readings gave a pooled lower bound on mean defrost response error ranging from {float(lo):.9g} to {float(hi):.9g}. The [test](SlackPlan.md) compares the exact difference, {float(hi-lo):.9g}, with 1e−12.

We used four folds of 512 previously examined synthetic training nights. Each fold built one table from 384 nights and excluded 128. Both weather orders, both actions and both solver steps stayed together. Within each fold, every reported placement gives the same code on every fitting reading.

## What the fitting rows determine

Across 1,024 within-step comparisons the attainable number of collisions ranged from {c} to {d}. Rounding alone forced {ties}. At least {c-ties} additional collisions remained with these fitting partitions. Tables fit the five-bit budget on {passed} of 4 folds.

""" + '\n'.join(groups) + """

## Fixed rules and sensitivity limits

Upper places each cut at its occupied upper reading. Middle uses the lower integer midpoint of its permissible range. Neither rule sees excluded readings when placing cuts. The four extrema deliberately use the excluded data. Count minimizes or maximizes collisions. Cost minimizes or maximizes the defrost bound. These limits quantify ambiguity. They are unsuitable as estimates of predictive skill.

Changes counts individual histories with unequal labels across solver steps. Pairs counts opposite orders receiving identical codes. On a collision the [bound](README.md) charges half the absolute difference in responses to idling with automatic defrost versus parking. All other comparisons contribute zero. Each step divides by all 128 excluded nights per fold or 512 pooled. The joint bound averages the two step means using a common table per fold.

""" + '\n'.join(table) + """

The [archive](slack.txt) includes exact fractions and integer cuts for each witness. Two dynamic programs checked the extrema and direct replay checked all reported placements. The ranges condition on the chosen fitting labels. A different partition can give different limits.

Run `python -B memory/slack_score.py` and `python -B memory/test_slack_report.py`.
"""


if __name__=='__main__':
    print(report(parse((HERE/'slack.txt').read_text().splitlines())),end='')
