"""Read both ends of the reported interval and check the scope of the claim."""
from decimal import Decimal as D,ROUND_CEILING,ROUND_FLOOR
from pathlib import Path


def verify(text,box,tilt):
    paragraph, = [p for p in text.split('\n\n') if p.startswith('How much measurement error')]
    last = box.splitlines()[-1].split()
    assert last[0]=='12'
    lower = D(last[-1])/10**8
    candidates = [D(line.split()[3]) for line in tilt.splitlines()[1:-1]]
    assert len(candidates)==4
    upper = (min(candidates)+D('2e-12'))*100
    assert lower<upper
    digits = D('.00001')
    lo = lower.quantize(digits,rounding=ROUND_FLOOR)
    hi = upper.quantize(digits,rounding=ROUND_CEILING)
    assert f'between {lo}% and {hi}%' in paragraph
    for term in ('0.2–0.4','0.6–0.8','independent relative errors','shared gain',
                 'tangent length at most 0.1','staf/RingBox.md','staf/RingTilt.md',
                 'synthetic','camera noise'):
        assert term in paragraph


if __name__=='__main__':
    root = Path(__file__).resolve().parent
    paper = (root.parent/'PAPER.md').read_text()
    box = (root/'ring-box.txt').read_text()
    tilt = (root/'ring-tilt.txt').read_text()
    verify(paper,box,tilt)
    for word in ('4.77672%','4.77778%','tangent length at most 0.1','synthetic'):
        try:
            verify(paper.replace(word,'?'),box,tilt)
        except AssertionError:
            continue
        raise AssertionError('missed changed claim')
