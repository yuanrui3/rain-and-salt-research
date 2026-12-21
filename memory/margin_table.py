"""Verify the archived radius witnesses without rerunning the optimizer."""
from fractions import Fraction as F
from pathlib import Path
from bisect import bisect_left,bisect_right

HERE = Path(__file__).resolve().parent


def collisions(values,nights,r,closed):
    """Join all overlapping input intervals. Count inseparable order pairs."""
    component = {}
    end = None
    group = 0
    for v in values:
        start = max(0,v-r)
        if end is None or start>end or (start==end and not closed):
            group += 1
        component[v] = group
        end = min(1,v+r)
    return sum(component[x]==component[y] for a,b in nights for x,y in zip(a,b,strict=True))


def verify(nights,prior,lines):
    values = sorted(set(F(v) for p in nights for h in p for v in h))
    earlier, = [row.split() for row in prior if row.startswith('31 ')]
    def test(path,r):
        cuts = [int(v) for v in path.split(',')]
        assert cuts==sorted(set(cuts)) and 1<=cuts[0]<=cuts[-1]<len(values)
        left = [values[i-1] for i in cuts]
        right = [values[i] for i in cuts]
        assert min(b-a for a,b in zip(left,right,strict=True))==2*r
        # Every cut lies strictly inside its gap at the midpoint. The old
        # threshold lies at the upper value, so a downward error can cross it.
        mids = [(x+y)/2 for x,y in zip(left,right,strict=True)]
        assert all(bisect_right(mids,v)==bisect_right(right,v) for v in values)
        assert any(bisect_right(right,v)>bisect_left(right,v) for v in values)
        changes = 0
        for a,b in nights:
            x,y = [[bisect_right(mids,v) for v in h] for h in (a,b)]
            assert x[0]!=y[0] and x[1]!=y[1]
            changes += int(x[0]!=x[1])+int(y[0]!=y[1])
        return changes,len(cuts)
    assert len(lines)==5 and lines[0]=='fixed 0'
    names = ('recentered','primary','any_changes','unlimited')
    rows = {}
    for key,data in zip(names,lines[1:],strict=True):
        tag,radius,precision,*rest = data.split()
        assert tag==key
        r,b = F(radius),int(precision)
        assert b>0 and F(1,2**(b+1))<r<=F(1,2**b)
        if tag=='recentered':
            assert not rest and test(earlier[-1],r)==(2,30)
        elif tag=='unlimited':
            assert collisions(values,nights,r,False)==0
            assert collisions(values,nights,r,True)>0
            assert not rest
        else:
            ok,cost,num,boundary,path = rest
            assert int(ok)==int(r>F(1,2**17))
            assert test(path,r)==(int(cost),int(num)) and int(num)<=31
            if tag=='primary':
                assert int(cost)==2 and (boundary=='infeasible' or int(boundary)>2)
            else:
                assert int(cost)>=2 and boundary=='infeasible'
        rows[key] = r,b
    assert list(rows.values())==sorted(rows.values())
    return rows


def format_table(lines):
    labels = ['Earlier partition, midpoint cuts','At most two changes','Any changes, five bits','No cut or change limit']
    table = ['| Requirement | Supremum of radius | Smallest b | At 16 fractional bits |',
             '|---|---:|---:|---|']
    for label,line in zip(labels,lines[1:],strict=True):
        _,r,b,*_ = line.split()
        mark = 'pass' if int(b)<=16 else 'fail'
        table.append(f'| {label} | {float(F(r)):.8e} | {b} | {mark} |')
    return '\n'.join(table)


if __name__=='__main__':
    from stable_score import load
    lines = (HERE/'margin.txt').read_text().splitlines()
    verify(load(HERE.parent,512)[0],(HERE/'changes.txt').read_text().splitlines(),lines)
    print(format_table(lines))
