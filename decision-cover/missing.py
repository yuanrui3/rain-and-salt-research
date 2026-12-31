"""Which actions are possible if one member's two predictions are unavailable?"""
from collections import Counter, defaultdict
from itertools import product

from replacement import PARTS, TABLES, choice, valid


def bounds(weights, parts, seen):
    """Input rows are consistent or missing. Each trip has independent unknown bits."""
    low,high = [],[]
    for bit,groups in zip((1,2),parts):
        fixed = {}
        for group,row in zip(groups,seen):
            if row is None:
                continue
            value = bool(row & bit)
            if fixed.setdefault(group,value)!=value:
                raise ValueError('inconsistent known inputs')
        low.append(sum(w for w,g in zip(weights,groups) if fixed.get(g,False)))
        high.append(sum(w for w,g in zip(weights,groups) if fixed.get(g,True)))
    a,b = low
    x,y = high
    w = sum(weights)
    result = set()
    if 2*max(a,b)<=w:
        result.add(0)
    if 2*x>w and x>=b:
        result.add(1)
    if 2*y>w and y>a:
        result.add(2)
    return result


def audit(weights):
    counts = Counter()
    examples = {}
    for parts in product(PARTS,repeat=2):
        outcomes = {t:choice(weights,t) for t in TABLES if valid(t,parts)}
        for t,action in outcomes.items():
            assert bounds(weights,parts,t)=={action}
            counts['complete'] += 1
        for i in range(3):
            groups = defaultdict(set)
            for t,action in outcomes.items():
                groups[t[:i]+(None,)+t[i+1:]].add(action)
            for seen,truth in groups.items():
                assert bounds(weights,parts,seen)==truth
                drop = choice(weights[:i]+weights[i+1:],seen[:i]+seen[i+1:])
                key = 'unique' if len(truth)==1 else 'ambiguous'
                counts[key] += 1
                counts['size'+str(len(truth))] += 1
                if drop not in truth:
                    counts[key+'_impossible'] += 1
                    examples.setdefault(key,(parts,seen,drop,sorted(truth)))
                if len(truth)==1:
                    counts['unique_home' if 0 in truth else 'unique_trip'] += 1
    return counts,examples


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    expected = {(1,2,3):(610,211,158,18,66,6),
                (2,2,3):(606,147,162,12,96,12),
                (1,3,5):(620,153,148,36,28,8)}
    for weights,row in expected.items():
        counts,examples = audit(weights)
        assert counts==audit(weights[::-1])[0]
        assert counts['complete']==484
        fields = 'unique unique_home ambiguous size3 unique_impossible ambiguous_impossible'
        assert tuple(counts[k] for k in fields.split())==row
        print(weights,dict(counts),examples)
