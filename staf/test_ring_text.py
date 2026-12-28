"""Check which assumptions and numbers support the manuscript's four-lamp example."""
from pathlib import Path


def verify(paper,table,slopes):
    claim, = [p for p in paper.split('\n\n') if p.startswith('A single unknown gain')]
    first,_,*rows = table.splitlines()
    assert len(rows)==36
    gain,gap = map(float,(first.split()[2],first.split()[-1]))
    assert '%.6f'%gain in claim and '%.6f'%gap in claim
    counts = [0,0]
    for row in rows:
        r,label,d,fixed,free,extra = row.split()
        zero = label=='diagonal' or float(d)==0
        assert (free=='<1e-11')==zero
        assert float(fixed)>0 and float(extra)>.16
        if not zero:
            assert float(free)>1e-11
        counts[int(zero)] += 1
    assert counts==[18,18]
    assert len(slopes.splitlines())==4
    for row in slopes.splitlines()[1:]:
        r,k,e1,e2,e3 = map(float,row.split())
        assert k!=0 and 0<e3<e2<e1 and e3<1e-5
    for term in ('staf/RingGain.md','staf/RingSlope.md','flat','diagonal','quadratic',
                 'synthetic','known gain','fifth','above 0.16'):
        assert term in claim


if __name__=='__main__':
    here = Path(__file__).resolve().parent
    verify((here.parent/'PAPER.md').read_text(),(here/'ring-gain.txt').read_text(),
           (here/'ring-slope.txt').read_text())
