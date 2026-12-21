"""Show occupied coefficients, interior zeros and skipped flanks."""
from strip_table import FAMILIES, read


def diagram(rows, payloads):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="505" '
           'viewBox="0 0 1040 505" role="img" aria-labelledby="title desc">',
           '<title id="title">Quantized slope changes, analytic stamp at twelve seconds</title>',
           '<desc id="desc">Each column compares two coefficient blocks. One horizontal '
           'strip spans the first to last nonzero coefficient. The two transformed '
           'layouts are coefficient order, not spatial maps.</desc>',
           '<rect width="1040" height="505" fill="white"/>']
    colors = ('#e6edef', '#136761', '#df8534')

    def label(x, y, body, size=16, bold=False):
        out.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" '
                   f'font-weight="{700 if bold else 400}" fill="#163545">{body}</text>')

    def box(x, y, color, width=8):
        out.append(f'<rect x="{x}" y="{y}" width="{width}" height="{width}" fill="{colors[color]}"/>')

    label(28, 36, 'How much of each strip would we have to store?', 26, True)
    label(28, 64, 'Analytic stamp at 12 seconds, outgoing edges. Each square is one four-bit coefficient. Read each row from left to right.')
    for j, text in enumerate(('Skipped zero', 'Nonzero coefficient', 'Zero inside a stored span')):
        box(28+290*j, 85, j, 15)
        label(52+290*j, 98, text)
    for j, family in enumerate(FAMILIES):
        x = 28+j*334
        row, = [r for r in rows if r['time'] == '12' and r['material'] == 'analytic'
                and r['assignment'] == 'out' and r['family'] == family]
        label(x, 143, family, 21, True)
        data = payloads[family]
        start = occupied = span = 0
        widths = (11, 12) if family == 'Split' else (13, 12)
        heights = (20, 16) if family == 'Split' else (16, 17)
        for b, (w, h) in enumerate(zip(widths, heights)):
            chunk = data[start+4:start+4+w*h//2]
            start += 4+w*h//2
            values = [((byte >> shift) & 15) != 7 for byte in chunk for shift in (0, 4)]
            for i in range(h):
                strip = values[i*w:(i+1)*w]
                for t, hit in enumerate(strip):
                    inside = any(strip[:t+1]) and any(strip[t:])
                    occupied += hit
                    span += inside
                    box(x+150*b+9*t, 164+i*9, 1 if hit else 2 if inside else 0)
            if b == 0:
                assert occupied == int(row['first_K'])
        assert start == len(data) and (occupied, span) == (int(row['K']), int(row['span']))
        label(x, 375, f'{occupied} occupied, {span-occupied} interior zeros')
        label(x, 403, f"Strip {row['strip']} B   ·   Mask {row['mask']} B   ·   Rank {row['rank']} B")
        label(x, 433, f"Selected  {row['mode']}   /   {row['bytes']} bytes", 17, True)
    label(28, 478, 'Only Direct has spatial rows. All three originals use 214 bytes each. Mode and peaks are included, offsets are excluded.', 15)
    return '\n'.join(out+['</svg>'])


if __name__ == '__main__':
    from trace import inputs, slopes, assign, ec
    sample, = [n for t, mat, n in inputs() if t == 12 and mat == 'analytic']
    edges = assign(slopes(sample[1])-slopes(sample[0]), False)
    print(diagram(read(), {family: ec.encode(family, edges) for family in FAMILIES}))
