"""Verify every row of the response error tables and the scope of the claims."""
from pathlib import Path
from itertools import product

HERE = Path(__file__).resolve().parent


def verify(raw,article,paper):
    header,support,columns,*lines = raw.splitlines()
    assert header=='reference_coverage both one neither'
    assert support=='original_nine 9 0 0'
    assert columns.split()[2:11]==[a+b for a,b in product('LTH',repeat=2)]
    assert len(lines)==4
    for row,expected in zip(lines,product(('neural','analytic'),('reference','predicted')),strict=True):
        mode,source,*numbers = row.split()
        assert (mode,source)==expected and all(n.isdecimal() for n in numbers)
        counts = list(map(int,numbers))
        matrix = counts[:9]
        drift,within,extra,total = counts[9:]
        assert sum(matrix)==drift==9 and matrix[-1]==within==5
        assert extra==0 and within+extra==total
        if mode=='neural':
            assert matrix[0]==3 and matrix[2]==1
        else:
            assert matrix[0]==4
        prefix = f'| {mode.title()} | {source.title()} | '
        cells = [' / '.join(numbers[j:j+3]) for j in (0,3,6)]
        for fields in (cells,numbers[9:]):
            assert article.count(prefix+' | '.join(fields)+' |')==1
    for phrase in ('Five of 164 synthetic storm pairs','both fell on three',
                   'normal error rose on one','positive reference coverage in all nine pairs',
                   'Matching counts alone','do not estimate rates on new storms'):
        assert article.count(phrase)==1
    for phrase in ('five of those nine pairs','both errors fell on three',
                   'five of 164 pairs in each of the four comparisons',
                   'a simulated target'):
        assert phrase in paper


if __name__=='__main__':
    verify((HERE/'accuracy_transfer.txt').read_text(),(HERE/'AccuracyTransfer.md').read_text(),
           (HERE.parent/'PAPER.md').read_text())
    print('PASS coverage, error matrices, intersections and scope')
