"""Check the two lower bounds for the 512-night family using printed witnesses."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product

assert __debug__
here = Path(__file__).resolve().parent
rows = [row.split() for row in (here / 'results.txt').read_text().splitlines()[1:]
        if row and not row.startswith('family')]
bounds = []
for group, step, fixed in [('plane', '2', 'WeatherFlag'), ('outside', '10', 'Combined')]:
    group_rows = [r for r in rows if r[1] == group and r[2] == 'material' and r[4] == '512']
    assert len(group_rows) == 6
    witness, = [r for r in group_rows if r[0] == step and r[3] == fixed]
    first, second, reported = map(F, witness[-3:])
    assert first > 0 and second >= first ** 2
    assert abs(first ** 2 / second - reported) < F(1, 10**13)
    assert reported == max(F(row[-1]) for row in group_rows)
    bounds.append(reported)

a, b = bounds
text = (here / 'README.md').read_text()
for lower, digits in [(max(a,b), 896), (a+b-a*b, 1518)]:
    assert lower > F(1,20) and int(lower*10000) == digits
    assert f'at least {digits/100:.2f}%' in text

# A four-atom fixture with identical marginal event probabilities under
# three different joint laws. Zero denotes a reversal in either group.
atoms = range(4)
def union(pairs):
    pairs = tuple(pairs)
    for j in (0,1):
        assert all(4*sum(p[j] == i for p in pairs) == len(pairs) for i in atoms)
    return F(sum(x == 0 or y == 0 for x,y in pairs), len(pairs))

assert union(product(atoms, repeat=2)) == F(7,16)
assert union(zip(atoms, atoms)) == F(1,4)
assert union(zip(atoms, reversed(atoms))) == F(1,2)
