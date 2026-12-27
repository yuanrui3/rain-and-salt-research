"""Redraw both panels from the three published storm tables."""
from pathlib import Path


def counts(folder):
    def rows(name):
        for line in (folder / name).read_text().splitlines():
            if line.startswith('| ') and line[2].isdigit():
                yield [x.strip() for x in line.strip('|').split('|')]

    changes = {int(r[0]): int(r[4]) for r in rows('FrostDepth.md') if len(r) == 7}
    unknown = {}
    for r in rows('FrostShared.md'):
        if r[1] == 'All':
            b = int(r[0])
            assert b in (8, 16) and int(r[7]) == changes[b]
            assert sum(map(int, r[6:9])) == 164
            unknown[b] = int(r[8])
    for row in rows('FrostTransfer.md'):
        b, _, _, u, agree, change, measured, lost, same, _ = map(int, row)
        assert b not in unknown and agree + change + u == 164
        assert u == lost + same and changes[b] == measured == change + lost
        unknown[b] = u
    assert set(changes) == set(unknown) == set(range(8, 17))
    return [(b, changes[b], unknown[b]) for b in sorted(changes)]


def render(data):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 510" role="img" aria-labelledby="title desc">',
           '<title id="title">Frost precision and drift rankings on 164 synthetic storm pairs</title>',
           '<desc id="desc">Measured changes include ties. The diagnostic left cases open at nine through thirteen bits. The panels use different scales.</desc>',
           '<rect width="900" height="510" fill="#faf9f5"/>',
           '<g font-family="Arial, sans-serif" fill="#193440">']

    def label(x, y, text, size=16, anchor='middle', weight=400):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}">{text}</text>')

    label(30, 35, 'Frost precision across 164 synthetic storm pairs', 25, 'start', 700)
    for panel, title, base, step, color in [
            (1, 'A    Pairs with a changed ranking in either channel, including ties', 232, 1.5, '#14756d'),
            (2, 'B    Pairs where the diagnostic could not decide whether a ranking changed', 408, 13, '#a64d29')]:
        label(30, base - 150 if panel == 1 else base - 128, title, 18, 'start', 700)
        svg.append(f'<path d="M40 {base}H860" stroke="#819294"/>')
        for i, row in enumerate(data):
            x, n = 90 + i * 90, row[panel]
            h = n * step
            svg.append(f'<rect x="{x-24}" y="{base-h:g}" width="48" height="{h:g}" fill="{color}"/>')
            label(x, f'{base-h-6:g}', n, 16, weight=700)
            label(x, base + 21, row[0])
    label(450, 455, 'Frost bits per cell', 17, weight=700)
    label(450, 489, 'Different vertical scales. The counts overlap. At 13 bits one interval missed zero within the tie band.', 16)
    return '\n'.join(svg + ['</g>', '</svg>', ''])


if __name__ == '__main__':
    print(render(counts(Path(__file__).resolve().parents[1] / 'penalties')), end='')
