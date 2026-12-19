"""Count paired material responses conditional on lower thickness drift."""
from itertools import product
from pathlib import Path


def read():
    lines = (Path(__file__).parent/'influence.txt').read_text().splitlines()
    rows = [r for r in map(str.split, lines) if r[:1] == ['joint'] and r[1] != 'precision']
    cells = {tuple(r[1:5]): int(r[5]) for r in rows}
    keys = set(product(('byte', 'continuous'), *(['LTH']*3)))
    if len(rows) != 54 or set(cells) != keys or min(cells.values()) < 0:
        raise ValueError('Incomplete table')
    for tag in ('byte', 'continuous'):
        subset = [cells[tag, 'L', k, k] for k in 'HLT']
        total = sum(v for key, v in cells.items() if key[0] == tag)
        eligible = sum(v for key, v in cells.items() if key[:2] == (tag, 'L'))
        if (total, eligible) != (164, 67):
            raise ValueError('Review figure denominator')
        yield subset + [eligible-sum(subset)]


def text(x, y, content, size=19, weight=400, color='#132f36'):
    print(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
          f'fill="{color}">{content}</text>')


def main():
    left, right = read()
    print('<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="424" viewBox="0 0 1060 424">')
    print('<title>Which material responses changed together?</title>')
    print('<desc>Of 164 weather pairs, 67 had lower thickness drift. '
          f'Both material drifts rose in {left[0]} with eight-bit frost and {right[0]} '
          'with continuous frost. Each bar counts pairs.</desc>')
    print('<rect width="1060" height="424" fill="#f6f9f7"/>')
    print('<g font-family="Arial, Helvetica, sans-serif">')
    text(36, 47, 'When thickness drift fell, what happened to shading?', 29, 700)
    text(36, 81, '67 of 164 pairs had lower thickness drift. Each column counts those same 67 pairs.',
         19, 400, '#45626a')
    text(36, 136, 'Roughness and normal drift', 19, 700)
    labels = ['Both rose', 'Both fell', 'Both tied', 'Different outcomes']
    for i, label in enumerate(labels):
        text(36, 184+49*i, label)
    for x, title, counts, color in [(350, 'Eight-bit frost', left, '#146d68'),
                                    (705, 'Continuous frost', right, '#85461c')]:
        text(x, 136, title, 20, 700, color)
        for i, count in enumerate(counts):
            y = 165 + i*49
            for w, fill in [(268, '#dfe8e6'), (4*count, color)]:
                print(f'<rect x="{x}" y="{y}" width="{w}" height="24" fill="{fill}"/>')
            text(x+279, y+19, count, 20, 700, color)
    text(36, 391, 'Higher versus lower interaction weight   ·   16 surface sites per pair   ·   Tie tolerance of 10⁻⁹',
         18, 400, '#45626a')
    print('</g></svg>')


if __name__ == '__main__':
    main()
