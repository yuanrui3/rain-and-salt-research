"""Closed-form evidence for the interpolation example. No selector call."""
from fractions import Fraction as F
from pathlib import Path


def check(text):
    rows=[line for line in text.splitlines() if line.startswith('| ') and not line.startswith('| Physical ')]
    expected=[]
    for z in (F(0),F(1,3),F(1,2),F(2,3),F(1)):
        # Directly normalize the two raw marginal totals.
        a=(2-2*z)*10/(10+10*z)
        b=2*z*10/(20-10*z)
        q=F(1,4)+F(3,8)*((a>=1)+(b>=1))
        bad=F(1,4)+F(3,8)*((2-2*z>=1)+(2*z>=1))
        expected.append(f'| {z} | {q} | {bad} |')
    assert rows==expected
    r=F(50,51)
    nominal=42*r**3+2*r**2
    gap=((50-nominal)/r**3,(50-nominal)/r)
    assert gap==(F(22551,2500),F(7517,867))
    assert (15+F(1,1000))*F(1,1000)/15==F(15001,15000000)
    assert '±16/15' in text and '±15001/15000000' in text
    assert 'does **not** give the same result' in text


if __name__=='__main__':
    assert __debug__
    check(Path(__file__).with_name('NormalizedPulse.md').read_text(encoding='utf8'))
    print('PASS interpolation rows and original failure retained')
