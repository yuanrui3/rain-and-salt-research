"""Draw relative changes within each stage from the published RMS table."""
from decimal import Decimal as D
from pathlib import Path


def text(x, y, label, size=18, weight=400, color='#183039', align='start'):
    print(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
          f'font-weight="{weight}" text-anchor="{align}">{label}</text>')


def box(x, y, w, h, color):
    print(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')


def main():
    rows = Path(__file__).with_name('stages.txt').read_text().splitlines()
    values = {}
    for line in rows[2:]:
        if not line.startswith('rms '):
            continue
        _, subset, channel, low, high, change, sign = line.split()
        delta = D(high)-D(low)
        if (subset, channel) in values or D(low) <= 0 or abs(delta-D(change)) > D('2e-14'):
            raise ValueError('Unexpected drift row')
        if ('T' if abs(delta) <= D('1e-9') else 'H' if delta > 0 else 'L') != sign:
            raise ValueError('Direction mismatch')
        values[subset, channel] = 100*delta/D(low)
    if len(values) != 32:
        raise ValueError('Expected 32 rows')
    stages = [('Thickness', 'ice'), ('Rime fraction', 'rime'), ('Frost signal', 'input'),
              ('After coverage', 'gated'), ('Base roughness', 'base'),
              ('Learned term', 'learned'), ('Full roughness', 'rough'),
              ('Before normalization', 'pre'), ('Unit normal', 'normal')]
    print('<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="596" viewBox="0 0 1160 596">')
    print('<title>Change in schedule drift at each material stage</title>')
    print('<desc>Higher versus lower interaction weight. The frost signal already shows '
          'the sign of both final changes for each precision and each subset.</desc>')
    box(0, 0, 1160, 596, '#f6f9f7')
    print('<g font-family="Arial, Helvetica, sans-serif">')
    text(32, 43, 'The frost signal already shows the change in direction', 29, 700)
    text(32, 75, 'Percent change in RMS drift with higher interaction weight. Each bar starts at zero.',
         19, color='#45626a')
    for j, (label, key) in enumerate(stages):
        y = 180+j*40
        box(20, y-25, 1120, 38, '#e3eeea' if j == 2 else '#ffffff' if j % 2 == 0 else '#f0f4f3')
        text(32, y, label, 18, 700 if j in (2, 6, 8) else 400)
    for column, tag in enumerate(('continuous', 'byte')):
        left = 240 + column*450
        text(left+210, 110, 'Continuous frost' if not column else 'Eight-bit frost', 21, 700, align='middle')
        for k, subset in enumerate(('all', 'omit30')):
            x = left+225*k
            text(x+98, 141, 'All 164 pairs' if not k else 'Without pair 30', 17, 600, align='middle')
            for j, (_, key) in enumerate(stages):
                value = values[subset, key if j < 2 else tag+'_'+key]
                if not -10 <= value <= 25:
                    raise ValueError('Revise common scale')
                offset = round(4*value, 2)
                y = 180+j*40
                color = '#146d68' if value < 0 else '#93481b'
                box(x+40+min(0, offset), y-13, abs(offset), 12, color)
                box(x+39, y-21, 1, 27, '#708686')
                text(x+206, y, f'{value:+.2f}%'.replace('-', '−'), 16, 600, color, 'end')
    text(32, 547, 'Thickness and rime are shared inputs. The two representations diverge at the frost signal.',
         18, color='#45626a')
    text(32, 575, 'Omitting pair 30 changes scoring only. The primary result includes all pairs.',
         18, color='#45626a')
    print('</g></svg>')


if __name__ == '__main__':
    main()
