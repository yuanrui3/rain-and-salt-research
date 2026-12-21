"""Pair the archived directions by assignment digest and channel. No model calls."""
from pathlib import Path
from collections import Counter
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent


def join():
    scores = (HERE.parent/'fold-choice/scores.txt').read_text().splitlines()[1:]
    replay = (HERE/'drift.txt').read_text().splitlines()[2:68]
    rows = {}
    for k in range(33):
        group = [s.split() for s in scores[5*k:5*k+5]]
        matches = [s.split() for s in replay[2*k:2*k+2]]
        assert all(int(r[0]) == k for r in group+matches)
        assert len({r[1] for r in group+matches}) == 1
        record = []
        for i, name in enumerate(('rough', 'normal')):
            raw, packed, last = group[i+3], group[i+1], matches[i]
            assert raw[2] == 'continuous_'+name and packed[2] == 'byte_'+name and last[2] == name
            assert packed[-1] == last[6] and abs(float(packed[5])-float(last[5])) < 1e-12
            path = raw[-1]+packed[-1]+last[10]
            assert set(path) <= set('LH')
            record.append(path)
        rows[k] = tuple(record)
    return rows


def flips(pair):
    return tuple(sum(p[i] != p[i+1] for p in pair) for i in (0, 1))


def figure(rows):
    keys = sorted(range(1, 33), key=lambda i: (flips(rows[i]), i))
    overlap = [i for i in keys if flips(rows[i]) == (2, 2)]
    root = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', width='1240', height='540',
                      viewBox='0 0 1240 540', role='img')
    ET.SubElement(root, 'title').text = 'Drift rankings for the same fits at three frost precisions'
    ET.SubElement(root, 'desc').text = ('Arrows indicate more or less drift at the higher weight. '
        'The two transitions reversed both rankings on the same splits '+', '.join(map(str, overlap))+'.')
    ink, muted, up, down = '#153342', '#496275', '#a3401f', '#006859'

    def label(x, y, text, size=16, fill=ink, bold=False, align='start'):
        ET.SubElement(root, 'text', {'x':str(x), 'y':str(y), 'font-size':str(size),
            'font-weight':'bold' if bold else 'normal', 'font-family':'Arial, sans-serif',
            'text-anchor':align, 'fill':fill}).text = str(text)

    def rect(x, y, w, h, fill):
        ET.SubElement(root, 'rect', x=str(x), y=str(y), width=str(w), height=str(h), fill=fill)

    rect(0, 0, 1240, 540, '#fcfbf7')
    label(24, 39, f'Both rankings reversed twice on {len(overlap)} of 32 alternative splits', 27, bold=True)
    label(24, 71, 'Read down each column. The training split stays fixed as the frost input changes.', 18, muted)
    label(24, 106, '▲ More drift at the higher weight', 16, up, True)
    label(337, 106, '▼ Less drift at the higher weight', 16, down, True)
    label(655, 106, '00   Original split', 16, muted)
    label(24, 149, 'Split', 16, muted)
    for channel, name in enumerate(('Roughness', 'Shading normals')):
        top = 183+channel*152
        label(24, top, name, 19, ink, True)
        for j, precision in enumerate(('Continuous', '8 bits', '7 bits')):
            label(24, top+34+j*34, precision, 16, muted)
    for column, k in enumerate([0]+keys):
        x = 203+column*31+(12 if column else 0)
        bg = '#f9e4b8' if k in overlap else '#dfeaf1' if not k else '#f0f2ef' if column%2 else '#fcfbf7'
        rect(x-15, 125, 30, 335, bg)
        label(x, 149, f'{k:02d}', 14, ink, True, 'middle')
        for channel, path in enumerate(rows[k]):
            for j, direction in enumerate(path):
                y = 211+channel*152+j*34
                sign = 1 if direction == 'H' else -1
                pts = f'{x},{y-8*sign} {x-8},{y+6*sign} {x+8},{y+6*sign}'
                ET.SubElement(root, 'polygon', points=pts, fill=up if sign == 1 else down,
                              id=f'split-{k}-{channel}-{j}')
    rect(24, 483, 18, 18, '#f9e4b8')
    label(53, 498, 'Two reversals in both channels. The final rankings match the continuous ones.', 17, ink, True)
    label(24, 525, 'All columns reuse 164 synthetic storm pairs. Arrows compare stability across update schedules.', 15, muted)
    ET.indent(root)
    return ET.tostring(root, encoding='unicode')


if __name__ == '__main__':
    print(figure(join()))
