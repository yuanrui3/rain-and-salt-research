"""Plot the prespecified primary comparison and its paired-level control."""
from fractions import Fraction
from pathlib import Path

rows = [s.split() for s in Path(__file__).with_name('position.txt').read_text().splitlines()]
data = {(int(r[2]), r[3]): Fraction(r[4]) for r in rows if r[:2] == ['case', '1']}
keys = [('final', 'Final depth', '#3D6086'),
        ('change', 'Change alone', '#C3592A'),
        ('levels', 'Both readings', '#087A70')]


def label(x, y, value, size=17, weight=400, anchor='start', colour='#183145'):
    print(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
          f'font-weight="{weight}" fill="{colour}">{value}</text>')


def box(x, y, w, h, colour, tag=''):
    print(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{colour}"{tag}/>')


print('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 502" '
      'width="1040" height="502" font-family="Arial, sans-serif">')
print('<title>Ambiguity of the drying history at thirteen probe positions</title>')
box(0, 0, 1040, 502, '#FFFFFF')
label(39, 42, 'What survives when we keep only the change?', 28, 700)
label(39, 73, 'Largest separation between histories that can give the same reading. Lower is better.', 19)
for j, (_, name, colour) in enumerate(keys):
    x = 41 + j*192
    box(x, 99, 16, 16, colour)
    label(x+24, 113, name, 18, 600)
label(1000, 113, 'Per reading error up to 1/256 mm', anchor='end')
for j, amount in enumerate(('1', '0.75', '0.5', '0.25', '0')):
    y = 152 + j*63
    box(73, y, 923, 1, '#B7C7CF')
    label(58, y+6, amount, anchor='end')
for i, c in enumerate(range(-6, 7)):
    x = 108+i*71
    for j, (key, _, colour) in enumerate(keys):
        h = round(252*float(data[c, key]), 5)
        box(x-25+17*j, round(404-h, 5), 15, h, colour, f' id="{key}_{c}"')
    label(x, 433, str(c).replace('-', '−'), 18, 500, 'middle')
label(535, 476, 'Nominal horizontal position of the probe centre (cm)', 18, 600, 'middle')
print('</svg>')
