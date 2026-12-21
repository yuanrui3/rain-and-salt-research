"""Independent join by digest, then check the figure and table against score differences."""
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent


def comparison(m, b):
    delta = D(b)-D(m)
    assert abs(delta) > D('1e-9')
    return delta > 0


def check():
    original = (HERE.parent/'fold-choice'/'scores.txt').read_text().splitlines()[1:]
    replay = (HERE/'drift.txt').read_text().splitlines()[2:68]
    by_id, values = {}, {}
    for row in original:
        k, digest, mode, main, both, *_ = row.split()
        assert by_id.setdefault(int(k), digest) == digest
        values[digest, mode] = comparison(main, both)
    assert set(by_id) == set(range(33)) and len(set(by_id.values())) == 33
    for row in replay:
        k, digest, mode, m, b, _, _, x, y, *_ = row.split()
        assert by_id[int(k)] == digest
        assert values[digest, 'byte_'+mode] == comparison(m, b)
        values[digest, 'seven_'+mode] = comparison(x, y)
    root = ET.parse(HERE/'paths.svg').getroot()
    tags = list(root.findall('{*}polygon'))
    assert len(tags) == 198
    glyphs = {t.get('id'):t for t in tags}
    labels = {int(t.text):int(t.get('x')) for t in root.findall('{*}text')
              if t.get('y') == '149' and t.text.isdigit()}
    assert len(labels) == len(set(labels.values())) == 33
    gold = {int(r.get('x'))+15 for r in root.findall('{*}rect')
            if r.get('fill') == '#f9e4b8' and r.get('width') == '30'}
    matrix = Counter()
    matches, overlap = 0, []
    for k, digest in sorted(by_id.items()):
        moves = [0, 0, 0]
        for c, mode in enumerate(('rough', 'normal')):
            path = [values[digest, prefix+mode] for prefix in ('continuous_', 'byte_', 'seven_')]
            for j, up in enumerate(path):
                triangle = glyphs[f'split-{k}-{c}-{j}']
                (x, y), (l, base), (r, same) = [map(int, pt.split(',')) for pt in triangle.get('points').split()]
                assert l < x == labels[k] < r and base == same
                assert (y < base) == up and (triangle.get('fill') == '#a3401f') == up
                assert abs(y-(211+c*152+j*34)) == 8
                moves[j] += int(up != path[(j+1)%3])
            if labels[k] in gold:
                assert path == [True, False, True]
        if not k:
            assert moves == [0, 0, 0]
            continue
        matrix[tuple(moves[:2])] += 1
        matches += moves[2] == 0
        if moves[:2] == [2, 2]:
            overlap.append(k)
    assert overlap == [6, 15, 20, 21, 22] and gold == {labels[k] for k in overlap}
    text = (HERE/'Paths.md').read_text()
    assert f'matching directions in {matches} alternatives' in text
    assert '6, 15, 20, 21 and 22' in text
    for a, label in enumerate(('Neither', 'One', 'Both')):
        cells = ' | '.join(str(matrix[a, b]) for b in range(3))
        assert f'| {label} | {cells} |' in text
    print('PASS 198 arrows, five highlighted columns and the full transition table')


if __name__ == '__main__':
    check()
