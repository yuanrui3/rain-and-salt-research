"""Verify four possible decisions using constructed component sums."""
from itertools import product
from coherence_table import parse,ORIGINS,MATERIALS,GROUPS
from coherence_figure import draw
from coherence_report import report
from test_coherence_report import verify


def fixture(a,b):
    lines = []
    for m,(i,j),g in product(MATERIALS,ORIGINS,GROUPS):
        d = a if i+j==0 else i-1
        k = b if i+j==0 else j-1
        full = 1 if i==j else -1
        numbers = [-2,d,k-d,full-k,k,full,4,3]
        label = lambda v:'win' if v<0 else 'loss' if v>0 else 'tie'
        words = ['win',label(d),label(k),label(full),'win',label(full)]
        lines.append(' '.join([m,str(i),str(j),g,*[str(v*1e-6) for v in numbers],*words]))
    return lines


if __name__=='__main__':
    for a,b in product((-1,1),repeat=2):
        lines = fixture(a,b)
        rows = parse(lines)
        verify(lines,draw(rows),report(rows))
