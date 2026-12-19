"""Verify the table by decimal arithmetic and draw the windy continuous case."""
from decimal import Decimal as D
from pathlib import Path
from xml.sax.saxutils import escape

here = Path(__file__).resolve().parent
report = (here/'results.txt').read_text(encoding='utf8').splitlines()
rows = (here/'interpretation.txt').read_text(encoding='utf8').splitlines()


def get(label, source):
    match = [line[len(label):].split() for line in source if line.startswith(label+' ')]
    assert len(match) == 1
    return match[0]


def audit(wind, step):
    # Keep only the requested six-metric table.
    block = report[report.index(wind)+1:]
    pos = block.index(step)
    block = block[pos+1:pos+8]
    values = []
    for method in ('last 4096', 'history 4096'):
        fields = get(method, block)
        assert len(fields) == 6
        total, effect = map(D, fields[:2])
        values.append((total, total-effect/2, effect/2))
    first, second = values
    gain = [a-b for a, b in zip(first, second)]
    saved = get(wind+' '+step, rows)
    assert list(map(D, saved[:5])) == [first[1], second[1], *gain]
    if gain[0]:
        share = gain[1]/gain[0]
        assert abs(share-D(saved[5])) <= D('5e-13')
        assert D(saved[6]) <= share <= D(saved[7])
    else:
        assert gain == [0, 0, 0] and saved[5:] == ['undefined']*3
    return [[d*1000 for d in row] for row in values]


if not __debug__:
    raise RuntimeError('Enable assertions')
for condition in ('Wind', 'Calm'):
    for reference in ('Continuous', 'Two seconds'):
        audit(condition, reference)

one, three = audit('Wind', 'Continuous')
ink, muted, teal, amber = '#132f36', '#45626a', '#146d68', '#c76b27'


def text(x, y, words, size=18, weight=400, color=ink, anchor='start'):
    print(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
          f'text-anchor="{anchor}" fill="{color}">{escape(words)}</text>')


def rect(x, y, w, h, color):
    print(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')


print('<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="456" viewBox="0 0 1060 456">')
print('<title>Ice thickness error with one or three readings</title>')
print('<desc>Most of the decrease is in the same-direction error shared by the two weather orders. '
      'The contribution from half the weather-order error falls only slightly.</desc>')
rect(0, 0, 1060, 456, '#f6f9f7')
print('<g font-family="Arial, Helvetica, sans-serif">')
text(36, 48, 'Where did the reduction in thickness error come from?', 29, 700)
text(36, 81, '96 simulated storms with wind  ·  4,096 exposure candidates  ·  continuous reference', 19, color=muted)
rect(36, 108, 16, 16, teal)
text(62, 122, 'Shared error magnitude', 18)
rect(324, 108, 16, 16, amber)
text(350, 122, 'Half the error in the effect of weather order', 18)
text(1020, 122, 'Total MAE (µm)', 18, 700, anchor='end')
left, scale = 207, 42
for tick in (0, 4, 8, 12, 16):
    x = left+scale*tick
    rect(x, 154, 1, 140, '#cddad8')
    text(x, 319, str(tick), 16, color=muted, anchor='middle')
for name, y, (total, common, half) in [('One reading', 167, one), ('Three readings', 238, three)]:
    text(36, y+28, name, 19, 700)
    rect(left, y, common*scale, 42, teal)
    rect(left+common*scale, y, half*scale, 42, amber)
    text(left+12, y+28, f'{common:.3f}', 19, 700, '#ffffff')
    text(left+total*scale+9, y+28, f'{half:.3f}', 17, 700, '#833f17')
    text(1020, y+28, f'{total:.3f}', 21, 700, anchor='end')
rect(36, 343, 984, 1, '#bdceca')
text(36, 382, f'Shared error fell by {one[1]-three[1]:.3f} µm. Half the effect error fell by {one[2]-three[2]:.3f} µm.', 21, 700)
text(36, 420, 'Each bar averages matched sites and storms. Components and totals are rounded independently.', 17, color=muted)
print('</g></svg>')
