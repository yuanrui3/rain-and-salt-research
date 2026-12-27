"""Check inclusion and all signed-error magnitudes without the score reducer."""
from fractions import Fraction as F
from pathlib import Path
import patch_selection as p


def verify():
    lines = Path(__file__).with_name('PatchSelection.md').read_text().splitlines()
    table = {}
    def check_row(name,values):
        if values:
            means = [sum((F(r[i],len(values)) for r in values.values()),F()) for i in range(3)]
            assert means[0]==0 and means[1]>means[2]
            cells = tuple(map(str,means))+('fixed',)
        else:
            cells = ('—',)*4
        assert p.summary(values)==cells
        assert lines.count(f'| {name} | {len(values)} | '+' | '.join(cells)+' |')==1
    delta = (0,-4,-2,0,2,4,6,6,6)
    for name,orig,chosen,full in p.runs():
        assert name not in table
        bound = {'patch':4,'pooled':1,'pixel':None,'absolute':None}[name]
        assert orig==(bound is not None)
        assert set(full)==set(range(-8,9))
        assert set(chosen)=={j for j in range(-8,9) if bound is not None and abs(j)>bound}
        for j,row in full.items():
            assert row==full[-j]==(0,abs(j),abs(j)-delta[abs(j)])
            if j in chosen:
                assert chosen[j]==row
        table[name] = chosen
        check_row(name,chosen)
        check_row('unfiltered',full)
    assert len(table)==4
    common = table['patch'].keys()&table['pooled'].keys()
    for k in ('patch','pooled'):
        assert sum(row[1]-row[2] for row in table[k].values())==44
        check_row('common',{j:table[k][j] for j in common})
    p.report()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
