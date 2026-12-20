"""Draw the predeclared pair attaining the largest same-mask film distance."""
from collections import defaultdict
from pathlib import Path
from math import sqrt

import reference as ref

records = Path(__file__).with_name('return_loss.txt').read_text().splitlines()
row, = [s.split() for s in records if s.startswith('score both film ')]
pair = list(map(int, row[5].split(',')))
assert 0 <= pair[0] < pair[1] <= 96
start = [[round(ref.thickness(x, y, 8, branch)*256) for x, y in ref.POINTS]
         for branch in (False, True)]
assert len(ref.POINTS) == 221


def fields(k):
    off, on = [[max(h-k, 0) for h in z] for z in start]
    return [v > 0 for v in off], [v > 0 for v in on], [a-b for a, b in zip(on, off)]


a, b = map(fields, pair)
assert a[:2] == b[:2]
diff = [x-y for x, y in zip(a[2], b[2])]
assert min(diff) >= 0 and max(diff) > 0
assert abs(sqrt(sum(d*d for d in diff)/221)/512 - float(row[4])) < 1e-12


def shade(amount):
    assert 0 <= amount <= 128
    if amount == 0:
        return '#e1e8e7'
    return '#' + ''.join(f'{lo+(hi-lo)*amount//128:02x}'
                         for lo, hi in ((255, 146), (219, 47), (152, 6)))


def label(x, y, text, size=19, weight=400, anchor='middle'):
    print(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
          f'text-anchor="{anchor}">{text}</text>')


def grid(cx, cy, values, mask):
    cells = defaultdict(list)
    for (x, y), v in zip(ref.POINTS, values, strict=True):
        color = '#12665d' if mask and v else shade(v)
        cells[color].append(f'M{cx+14*x-6} {cy-14*y-6}h12v12h-12Z')
    for color, path in cells.items():
        print(f'<path fill="{color}" d="{" ".join(path)}"/>')


print('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="622" viewBox="0 0 1080 622">')
print('<title>Two drying amounts and the stamp response across 221 sites</title>')
print('<rect width="1080" height="622" rx="12" fill="#f8faf9"/>')
print('<g font-family="Arial, sans-serif" fill="#172e36">')
label(35, 43, 'The same wet areas can hide different stamp depths', 28, 700, 'start')
columns = (310, 594, 878)
for x, heading in zip(columns, ('Without stamp', 'With stamp', 'Added film'), strict=True):
    label(x, 91, heading, 22, 700)
for k, cy, data in zip(pair, (206, 412), (a, b), strict=True):
    label(38, cy-8, 'Loss', 18, 400, 'start')
    label(38, cy+21, f'{k}/256 mm', 21, 700, 'start')
    for j, column in enumerate(columns):
        grid(column, cy, data[j], j < 2)
for x, color, text in ((42, '#12665d', 'Wet'), (155, shade(0), 'Dry or zero added film')):
    print(f'<rect x="{x}" y="544" width="20" height="20" fill="{color}"/>')
    label(x+29, 560, text, 18, 400, 'start')
label(669, 559, 'Added film', 18, 400, 'end')
for j in range(128):
    print(f'<rect x="{695+2*j}" y="542" width="2" height="20" fill="{shade(j+1)}"/>')
label(695, 587, '0', 17)
label(951, 587, '0.5 mm', 17)
print('</g></svg>')
