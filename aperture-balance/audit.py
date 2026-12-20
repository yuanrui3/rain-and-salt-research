"""Independent check from the previously published nominal discrepancies."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
RADII = (F(0),F(41,40),F(41,20))
LIMITS = (F(0),F(1,10),F(1,4),F(1,2),F(3,4),F(1))


def discrepancy(d,m):
    # d is the original discrepancy relative to a constant. Convert the
    # candidate ratio to the same coordinates and subtract contrasts.
    c = (m-1)/(m+1)
    return max(F(0),(d-c)/(1-d*c))


def audit(report,source):
    targets = {}
    for line in source.splitlines()[1:]:
        name,band,count,lo,hi,*angles = line.split()
        if band=='700':
            assert count=='294' and angles==['45','0','70','60']
            assert name not in targets and lo==hi and 0<F(lo)<1
            targets[name] = F(lo)
    assert sorted(targets)==['S1','S2','S3']
    rows = report.splitlines()
    assert len(rows)==74 and rows[19].startswith('radius_deg eta sample ')
    brackets = {}
    for row,(g,cap) in zip(rows[1:19],product(RADII,LIMITS)):
        radius,eta,a,b,i,j = row.split()
        assert (F(radius),F(eta))==(g,cap)
        l,u = F(a),F(b)
        assert 1<=l<=u
        if not g:
            assert l==u==1
        for bound,k,limit in ((l,i,2048),(u,j,2047)):
            assert (k=='diffuse' and bound==1) or (bound>1 and 0<=int(k)<=limit)
        if cap:
            assert last[0]<=l and last[1]<=u
        last = brackets[g,cap] = l,u
    decisions = {}
    for line,key in zip(rows[20:],product(RADII,LIMITS,sorted(targets))):
        radius,eta,name,low,high,*flags = line.split()
        assert (F(radius),F(eta),name)==key and len(flags)==3
        g,cap,_ = key
        l,u = brackets[g,cap]
        d = targets[name]
        best,worst = discrepancy(d,u),discrepancy(d,l)
        assert 0<=best<=worst<=d
        assert 0<=100*best-F(low)<F(1,10**6)
        assert 0<=F(high)-100*worst<F(1,10**6)
        for pct,flag in zip((1,2,5),flags):
            if best*100>pct:
                expected = 'excluded'
            elif worst*100<pct or d*100<=pct:
                expected = 'compatible'
            else:
                expected = 'unresolved'
            assert flag==expected
            decisions[g,cap,name,pct] = flag
    assert len(decisions)==162
    return decisions


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    text = (HERE/'results.txt').read_text(encoding='ascii')
    source = (HERE.parent/'cross-view'/'bounds.txt').read_text(encoding='ascii')
    labels = audit(text,source)
    # Exercise the independent audit on a changed decision, swapped input
    # direction, missing row, wrong rounding and a repeated specimen.
    rows = text.splitlines()
    fields = rows[20].split()
    bad_flag = 'unresolved' if fields[-1]=='excluded' else 'excluded'
    changed = [text.replace(rows[20],' '.join(fields[:-1]+[bad_flag]),1),
               text.replace(rows[20],' '.join(fields[:3]+['-1']+fields[4:]),1),
               '\n'.join(rows[:-1]),text.replace(rows[21],rows[20],1)]
    for record,evidence in [(x,source) for x in changed]+[(text,source.replace('45 0 70 60','70 60 45 0'))]:
        try:
            audit(record,evidence)
        except AssertionError:
            continue
        raise AssertionError('audit accepted a corrupt record')
    print('PASS',len(labels),'decisions and 5 corruptions')
