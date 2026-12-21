"""Check that the geometric illustration and the reported cells still agree."""
from fractions import Fraction as F
from pathlib import Path
from ast import literal_eval

from test_three_drops import invented


def check(text):
    h,arms = invented()
    records = [line.strip('|').split('|') for line in text.splitlines() if line.startswith('| ')][1:]
    assert len(records) == 5
    for i,(mask,first,second) in enumerate(records):
        for arm,entry in zip(arms,(first,second),strict=True):
            values,weights = arm[i]
            assert weights == (F(mask.strip()),)*4
            assert values == tuple(h*j for j in literal_eval(entry.strip()))
    assert 'h for the stored value of 63/255' in text
    assert '− (25/64)(d₁ + d₂ + d₃)² + s₄²/64' in text
    assert '0.18²/64 = 81/160000' in text
    assert '5 Δ / h² = −2031/160000' in text
    assert '25/64 − (0.18/0.48)²/64' in text
    assert 'n = 2k + 1 drops' in text
    assert 'The readings are invented.' in text
    assert 'The protocol returns unresolved' in text
    assert '](drops.svg)' in text


if __name__ == '__main__':
    text = Path(__file__).with_name('ThreeDrops.md').read_text()
    check(text)
    for old,new in [('5/8 |','3/8 |'), ('1,2,2,3','1,2,3,3'), ('−2031','2031'),
                    ('81/160000','81/16000'), ('2k + 1','2k'), ('unresolved','positive'),
                    ('The readings are invented.',''),('63/255','64/255')]:
        assert old in text
        try:
            check(text.replace(old,new))
        except AssertionError:
            continue
        raise AssertionError(old)
    print('PASS invented cells, sign, scale, scope and eight rejected edits')
