"""Match the working paper to records without pooling across protocols."""
from reading_claims import HERE,ROOT,assignment,draws,physical,panes,rows,main,D
from io import StringIO
from contextlib import redirect_stdout
from collections import Counter

def number(v):
    return f'{v:+.7f}'.replace('-','−')

def check(paper):
    abstract=paper.split('## Abstract')[1].split('## 1.')[0]
    assignment_text,=[v for v in paper.splitlines() if '(fold-choice/Results.md)' in v]
    assignment_rows=dict(assignment())
    assert assignment_rows['byte']=={'LHH':18,'LLL':14}
    assert assignment_rows['continuous']=={'LHH':22,'LLL':8,'LLH':2}
    assert 'both rose in 18 assignments and both fell in 14' in assignment_text
    assert 'At the original feature draw' in assignment_text
    grid=draws()
    assert len(grid)==64 and Counter(t for t,v in grid.values())=={'LHH':32,'LLL':28,'LHL':3,'LLH':1}
    assert sum(t=='LHH' and j==0 for (_,j),(t,v) in grid.items())==6
    assert Counter(v for t,v in grid.values())=={'L':60,'H':4}
    assert 'higher weight reduced error in 60 of 64 combinations' in abstract
    assert 'Thickness contrast error fell in 60 of 64 combinations' in paper
    assert 'rose together in 32 combinations, fell together in 28 and moved in opposite directions in four' in paper
    assert 'original assignment alone, 6 of 16 draws' in paper

    avg,=[r for r in rows('article/reader-coarse.txt') if r[0]=='average']
    phrase=f'{D(avg[1]):.8f} per endpoint and {D(avg[2]):.8f} per weather contrast'
    assert phrase in paper
    frost=rows('article/reader-frost-support.txt')
    assert frost[1]==['reference','143','59','126','2']
    assert 'Among 328 histories, 143 had zero reference coverage' in paper
    assert 'Of the 185 with positive coverage, 59 had reference frost below' in paper
    group,=[r for r in frost if r[0]=='inside']
    assert group[1]=='58' and D(group[2])<D(group[4]) and D(group[3])<D(group[5])
    assert '[58 pairs](article/ReaderFrostSupport.md)' in paper
    assert 'cannot isolate the effect of extrapolation' in paper
    values,counts=physical()
    a,b,c=values
    assert (f'{a:.6f} mm with physical proposals throughout, {b:.6f} mm with a correction only at the end '
            f'and {c:.6f} mm with corrections at every step') in paper
    assert counts==['3','10','43']
    assert 'increased error in 43 pairs, decreased it in three and tied in ten' in paper
    assert '32 of 64 minutes and 24 of 128 minutes' in paper

    for k,gap,lo,hi,analytic in panes((ROOT/'coupled/results.txt').read_text()):
        label={'test':'Ordinary','longer':'Longer'}[k]
        expected=f'| {label} | {number(gap)} | [{number(lo)}, {number(hi)}] | {number(analytic)} |'
        assert paper.count(expected)==1
    assert 'Both neural intervals include zero and the original joint criterion failed' in paper
    assert 'idle minus parked roughness' in paper and '128 synthetic nights' in paper
    assert 'nonzero circulation around a closed square' in paper
    assert 'fixed synthetic patch](materials/NormalFieldProof.md)' in paper

if __name__=='__main__':
    assert __debug__
    paper=(ROOT/'PAPER.md').read_text()
    with redirect_stdout(StringIO()) as buf:
        main()
    assert buf.getvalue()==(HERE/'reading-claims.txt').read_text()
    check(paper)
    for src,dst in [('6 of 16 draws','6 of 64 draws'),('0.00057885 per endpoint','0.00030610 per endpoint'),
                    ('−0.0084497','+0.0084497'),('0.036862 mm','0.036862 µm'),
                    ('−0.0185411','−0.0095501'),('58 pairs](article/ReaderFrostSupport','59 pairs](article/ReaderFrostSupport'),
                    ('idle minus parked roughness','parked minus idle roughness')]:
        assert src in paper
        try:
            check(paper.replace(src,dst))
        except AssertionError:
            continue
        raise AssertionError(src)
