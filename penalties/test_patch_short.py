"""Check the specular comparison inside the short paper."""
from pathlib import Path


def verify(text,root):
    rows = [s.split() for s in (root/'patch-drift.txt').read_text().splitlines()]
    for start in ('0','1'):
        high,low = [float(next(r[3] for r in rows if r[:3]==['float',start,k]))
                    for k in ('both','main')]
        assert low<high and f'from {low:.5f} to {high:.5f}' in text
    assert rows[4][:3]==['float','0','omit'] and float(rows[4][3])>0
    gap = float((root/'patch-support.txt').read_text().splitlines()[-1].split()[1])
    assert -1.001e-12<gap< -1e-12 and '10⁻¹² in squared units' in text
    for phrase in ('33 equally weighted directions scored separately','every single storm deletion',
                   'Without the overhead light','deliberately chosen simultaneous mixture',
                   '../penalties/PatchDrift.md','../penalties/PatchSupport.md'):
        assert phrase in text


if __name__=='__main__':
    root = Path(__file__).resolve().parent
    paper = (root.parent/'article/ShortPaper.md').read_text()
    start = 'With the original eight-bit frost and equal storm weights'
    assert paper.count(start)==1
    text = paper.split(start)[1].split('\n\n')[0]
    verify(text,root)
    for phrase in ('0.03021','0.00193','Without the overhead light','deliberately chosen','10⁻¹²'):
        try:
            verify(text.replace(phrase,'?'),root)
        except AssertionError:
            continue
        raise AssertionError(phrase)
