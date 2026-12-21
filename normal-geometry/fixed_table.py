"""Generate a compact description of each archived cap decision."""
from fractions import Fraction as F
from pathlib import Path
from fixed_audit import audit


def coordinate(v):
    v = F(v)
    if max(abs(v.numerator), v.denominator) <= 100:
        return str(v)
    return f'≈{float(v):.7f}'


def table(lines):
    audit(lines)
    summary, examples = [], []
    for i, line in enumerate(lines):
        fields = line.split()
        if fields[0] == 'case':
            name = 'Eight-bit' if fields[1] == 'byte' else 'Continuous'
            label = 'All' if fields[2] == 'all' else 'Omit 30'
            prefix = f'| {name} | {label} |'
            counts, present = [0, 0], {1: 'missing', -1: 'missing'}
        elif fields[0] == 'proof':
            counts[int(fields[1])] += int(fields[4])
        elif fields[0] == 'witness':
            sign = int(fields[1])
            x, y = map(coordinate, fields[2:])
            values = [float(lines[i+k].split()[-1]) for k in (1, 2)]
            present[sign] = f'({x}, {y})'
            examples.append(f'{prefix} ({x}, {y}) | {values[0]:+.6e} | {values[1]:+.6e} |')
        elif fields[0] == 'decision':
            summary.append(f'{prefix} {fields[1]} | {fields[3]} | {present[1]} | {present[-1]} | '
                           f'{counts[0]} / {counts[1]} |')
        elif fields[0] == 'withheld':
            summary.append(f'{prefix} withheld | unresolved | — | — | — |')
    assert len(summary) == 4
    return summary, examples


if __name__ == '__main__':
    for group in table(Path(__file__).with_name('fixed.txt').read_text().splitlines()):
        print(*group, sep='\n')
        print()
