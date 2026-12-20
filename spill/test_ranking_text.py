"""Trace reported sign decisions and example laws to the ranking archive."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check(text,paper,rows):
    table = [line for line in text.splitlines() if line.startswith(('| All |','| Omit 30 |'))]
    assert len(table)==8
    for i,line in enumerate(table):
        subset,tag,law,x,y,status,*_ = rows[1+i].split()
        assert x==y==status
        expected = 'mixed' if subset=='omit30' and tag=='continuous' else 'positive'
        assert status==expected
        words = {'all':'All','omit30':'Omit 30'}[subset]
        low,high = [float(rows[j].split()[4])*1e9 for j in (10+2*i,11+2*i)]
        assert line==f'| {words} | {tag} | {law} | {low:.3f} | {high:.3f} | {status} |'
    for i in (18,19):
        cells = rows[i].split()
        assert cells[:3]==['omit30','continuous','monotone']
        left,right = map(float,cells[8:10])
        direction = 'falls' if right<left else 'rises'
        assert f'{direction} from {left:.9f} to {right:.9f}' in text
        a,b = map(float,cells[6:8])
        assert 2*b>a and a>0
        if i==18:
            assert f'k ≈ −{-float(cells[5]):.6f}' in text
            assert f'A = {a:.2f} and B ≈ {b:.6f}' in text
        else:
            assert f'A = {a:.2f} and B = {b:.2f}' in text
    assert 'between 0.9149 and 0.9150' in text
    for phrase in ('With all 164 pairs, the higher weight gave more drift for every',
                   '16 sites used different fixed curves',
                   'two increasing curves gave opposite rankings with continuous frost',
                   'still gave more drift throughout the family with eight-bit frost'):
        assert phrase in paper


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    text = (HERE/'RankingResults.md').read_text()
    paper = (HERE.parent/'PAPER.md').read_text()
    rows = (HERE/'ranking.txt').read_text().splitlines()
    check(text,paper,rows)
    for phrase in ('21.572','0.000435153','0.9149','16 sites used different fixed curves',
                   'gave opposite rankings','throughout the family with eight-bit'):
        try:
            check(text.replace(phrase,'?'),paper.replace(phrase,'?'),rows)
        except AssertionError:
            continue
        raise AssertionError('unchecked claim '+phrase)
    print('Eight signs, extrema, reversal and article claims verified')
