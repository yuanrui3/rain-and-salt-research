"""Cross-check every simultaneous gap from the original published overhead rows."""
import csv
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from together import HERE,compare,category,multiplier


def verify(text,doc):
    rows = compare(text)
    raw = {}
    for r in csv.DictReader(text.splitlines(),delimiter=' '):
        raw.setdefault((int(r['x']),int(r['y'])),{})[r['lamp']] = D(r['compact'])-D(r['full'])
    with localcontext() as ctx:
        ctx.prec = 64
        # Independent via half-angle identities and the positive cosine.
        c45 = (D(1)/2).sqrt()
        c75 = ((1-D(3).sqrt()/2)/2).sqrt()
        scale = ((1+4*c45+4*c75)/9)**2
        lo,hi = multiplier()
        assert lo<F(scale)<hi
        assert f'{scale:.6f}' in doc
        lower = [0,0,0]
        for key,gaps in rows.items():
            uniform = sum(raw[key].values())/9
            together = scale*raw[key]['Z']
            items = [uniform,together,uniform-together]
            line, = [s for s in doc.splitlines() if s.startswith(f'| {key} |')]
            parts = line.split('|')
            assert len(parts)==8
            for j,(v,(a,b),pos) in enumerate(zip(items,gaps,(2,5,6),strict=True)):
                assert a<=F(v)<=b
                q = F(parts[pos].strip())/10**9
                assert max(abs(q-a),abs(q-b))<F(1,2*10**13)
                assert category((a,b)) in ('lower','higher')
                lower[j] += category((a,b))=='lower'
    assert lower==[16,5,16]
    for token in ('reversed the ranking at 11 of 16 positions','reduced directional error variance at all 16',
                  'no ties or uncertain categories','0.292045'):
        assert token in doc


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    text = (HERE/'defrost_light.txt').read_text()
    article = (HERE/'LampMix.md').read_text()
    verify(text,article)
    for j in range(5,13):
        lines = text.splitlines()
        fields = lines[1].split()
        fields[j] = '1'
        lines[1] = ' '.join(fields)
        try:
            compare('\n'.join(lines))
        except ValueError:
            continue
        raise AssertionError('missed signed or projection count change')
    for token in ('0.1321','-67.5047','0.292045','11 of 16 positions'):
        try:
            verify(text,article.replace(token,'?'))
        except (AssertionError,ValueError):
            continue
        raise AssertionError('changed claim accepted')
    print('PASS 48 interval comparisons, independent multiplier and twelve corruptions')
