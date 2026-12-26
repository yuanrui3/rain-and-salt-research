"""Audit the published summaries with explicit integer ratios and tuple blocks."""
from pathlib import Path
from joint_score import tables, tuple_count


def code(v,c):
    num,den = float(v).as_integer_ratio()
    if c<3:
        num,den = num+den,den*2
    whole,resid = divmod(num*255,den)
    return whole+int(2*resid>=den),2*resid==den


def audit(mode,report,baseline):
    source,second = tables(mode)
    samples = []
    for a,b in zip(source,second):
        rows = []
        for k,(u,v) in enumerate(zip(a,b)):
            row = []
            for c in range(4):
                value,tie = code(u[c],c)
                assert value == code(v[c],c)[0]
                assert tie == (k==0 and c<2)
                if tie:
                    assert u[c]==0 and value==128
                row.append(value)
            rows.append(tuple(row))
        groups = [[r[3:] for r in rows],[r[:3] for r in rows],rows]
        counts = tuple(tuple_count(g) for g in groups)
        if counts[1]==1:
            assert len(set(groups[1]))==1 and counts[0]==counts[2]
        samples.append(counts)
    assert len(samples)==16
    for name,values in zip(('roughness','normal','joint'),zip(*samples)):
        s = sorted(values)
        hist = []
        for width in range(24):
            n = sum(2**(width-1)<x<=2**width for x in s)
            if n:
                hist.append(f'{width} bits × {n}')
        line = f'{s[0]} | {(s[7]+s[8])/2} | {s[-1]} | '+', '.join(hist)
        assert f'| {mode} | {name} | {line} |' in report
        if name=='roughness':
            assert f'| {mode} | 8 | {line} |' in baseline
    for c,n in [('x',16),('y',16),('z',0),('roughness',0)]:
        assert f'| {mode} | {c} | {n} | {n} | 0 |' in report
    return sum(j>next(2**w for w in range(24) if 2**w>=max(r,n)) for r,n,j in samples)


root = Path(__file__).resolve().parent
text = (root/'JointResults.md').read_text()
prior = (root/'ShadedResults.md').read_text()
assert [audit(m,text,prior) for m in ('neural','analytic')]==[5,3]
assert 'missed the strict majority criterion' in text
assert '5 of 16 neural sites and 3 of 16 analytic sites' in text
print('Checked scalar baselines, paired widths, ties at zero input and shader codes.')
paper = (root.parent/'PAPER.md').read_text()
assert '[5 of 16 neural sites](contact/JointResults.md)' in paper
assert 'This missed the planned minimum of nine. The analytic control gave 3 of 16.' in paper
