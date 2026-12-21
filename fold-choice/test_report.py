"""Check the manuscript and table against all archived assignment contrasts."""
from collections import Counter
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent


def counts():
    rows = (HERE/'scores.txt').read_text().splitlines()[1:]
    assert len(rows) == 165
    names = ['Thickness', 'Eight-bit roughness', 'Eight-bit normal',
             'Continuous roughness', 'Continuous normal']
    for label, j in zip(names, range(5), strict=True):
        values = [float(line.split()[5]) for line in rows[5+j::5]]
        assert len(values) == 32
        lower = sum(x < -1e-9 for x in values)
        higher = sum(x > 1e-9 for x in values)
        stats = min(values), median(values), max(values)
        yield '| ' + ' | '.join([label, str(lower), str(32-lower-higher), str(higher),
                                  *(f'{x*1e6:+.2f}'.replace('-', '−') for x in stats)]) + ' |'
    signs = [row.split()[-1] for row in rows[5:]]
    byte = Counter(zip(signs[::5], signs[1::5], signs[2::5], strict=True))
    raw = Counter(zip(signs[::5], signs[3::5], signs[4::5], strict=True))
    assert byte == {('L','H','H'):18, ('L','L','L'):14}
    assert raw == {('L','H','H'):22, ('L','L','L'):8, ('L','L','H'):2}


def check(report, paper):
    table = [s for s in report.splitlines() if s.startswith('| ')][1:]
    assert table == list(counts())
    for claim in ('In 18 assignments', 'In the other 14 it decreased both',
                  'in 22 assignments and fell together in eight',
                  'other two had lower roughness drift and higher normal drift',
                  'no new weather observations'):
        assert claim in report
    abstract = paper.split('## Abstract')[1].split('## 1.')[0]
    assert 'thickness drift fell in all 32 comparisons, while both eight-bit shading drifts rose in 18 and fell in 14' in abstract
    section, = [s for s in paper.splitlines() if '(fold-choice/Results.md)' in s]
    for claim in ('all 164 pairs', 'all 32 alternative assignments',
                  'both rose in 18 assignments and both fell in 14',
                  'rose together in 22 and fell together in eight',
                  'All assignments reused the same storms'):
        assert claim in section


def run():
    report = (HERE/'Results.md').read_text(encoding='utf8')
    source = HERE.parent/'PAPER.md'
    if not source.exists():
        source = HERE.parent/'Manuscript.md'
    paper = source.read_text(encoding='utf8')
    check(report, paper)
    for i, token in enumerate(('−137.97', 'In 18 assignments', 'lower roughness drift',
                               'all 32 alternative', 'in 14', 'in 22 and fell')):
        docs = [report, paper]
        idx = int(i >= 3)
        assert token in docs[idx]
        docs[idx] = docs[idx].replace(token, 'altered')
        try:
            check(*docs)
        except AssertionError:
            continue
        raise AssertionError(token)
    print('PASS five RMS rows, joint counts, manuscript and six rejected edits')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
