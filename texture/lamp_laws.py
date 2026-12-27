"""Compute exact distributions at both thresholds from the published lamp rows."""
from fractions import Fraction as F
from pathlib import Path
from lamp_mass import read, boundary, LAMPS

HERE = Path(__file__).resolve().parent


def laws(source):
    rows = ['x y target uniform distance expected '+' '.join(LAMPS)]
    for (x,y),gaps in sorted(read(source).items()):
        mean = sum(gaps.values())/9
        for target in (F(-1,10**12),F(0)):
            fields = [x,y,target,mean]
            result = boundary(gaps,target)
            if result is None:
                fields.extend(['NA']*11)
            else:
                distance,law = result
                fields.extend([distance,sum(law[l]*gaps[l] for l in LAMPS)])
                fields.extend(law[l] for l in LAMPS)
            rows.append(' '.join(map(str,fields)))
    return '\n'.join(rows)+'\n'


if __name__=='__main__':
    print(laws((HERE/'defrost_light.txt').read_text()),end='')
