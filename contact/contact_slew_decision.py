"""Boundary at which a unique ample contrast label ceases to be forced."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from contact_slew import SPEEDS,ROOT,release,records
from contact_bias_decision import decide

PLAN = 'd767cf5680bedd82ba97bd29a8603863fcfa2677f8c5718221d7ab317c0dbd33'


def boundary(y,group,r):
    start = decide(y,group,r)
    if start=='ambiguous':
        return start,None,'initial'
    if start=='censored':
        s = release(y[10:],group,r)
        return start,s,'at' if s is not None else 'stable'
    bound,e = 20-2*r,2*r
    d = min(bound,e)
    critical = []
    left = 1 if start=='never' else int(start)
    for i in range(max(left,2),13):
        if group=='reset' and i>=6:
            continue
        if i==left:
            # A quiet left endpoint defeats this bracket, including equality.
            need = abs(y[i])-10-e
            assert need>d
            if need<=bound:
                critical.append((F(need-d,i-1),'at'))
        else:
            # A later resolution requires strict inequality.
            need = 10-abs(y[i])-e
            assert need>=d
            if need<bound:
                critical.append((F(need-d,i-1),'above'))
    if not critical:
        return start,None,'stable'
    s = min(k for k,_ in critical)
    return start,s,'at' if (s,'at') in critical else 'above'


def label(rule,speed):
    if speed<0:
        raise ValueError('negative speed')
    start,s,side = rule
    if s is not None and (speed>s or (speed==s and side=='at')):
        return 'ambiguous'
    return start


def main():
    assert __debug__ and sha256((ROOT/'ContactSlewDecisionPlan.md').read_bytes()).hexdigest()==PLAN
    curves = records()
    rules = {}
    print('case group residual initial speed boundary')
    for name,group,r in product(curves,('channel','reset'),range(11)):
        y = [z[0] for z in curves[name][1]['signed']]
        result = boundary(y,group,r)
        rules[name,group,r] = result
        start,s,side = result
        print(name,group,r,start,'-' if s is None else s,side)
    columns = ['never']+list(map(str,range(2,10)))+['censored','ambiguous']
    print('group speed',*columns)
    for grouping,s in product(('channel','reset'),SPEEDS):
        c = Counter(label(v,s) for (_,group,r),v in rules.items() if group==grouping)
        assert sum(c[k] for k in columns)==121
        print(grouping,s,*(c[k] for k in columns))


if __name__=='__main__':
    main()
