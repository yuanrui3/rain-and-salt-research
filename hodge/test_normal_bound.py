"""Audit retrospective table and challenge both endpoint checks."""
from fractions import Fraction as F
import numpy as np
from report import HERE, parse
from normal_bound import rows, down, up, floor, independent
from certificate import certify_floor, chord_upper, Q


def rejected(fn, *args):
    try:
        fn(*args)
    except AssertionError:
        return
    raise AssertionError('impossible certificate accepted')


def check(text, data):
    tally = {False: 0, True: 0}
    record = (HERE/'normal_bound.txt').read_text().splitlines()[2:]
    for (key, lower, upper, separated), line in zip(rows(data), record, strict=True):
        t, mat, edge = key
        code = 'separated' if separated else 'unresolved'
        assert line.split() == [str(t), mat, edge, down(lower), up(upper), code]
        assert F(down(lower)) <= lower and F(up(upper)) >= upper
        assert separated == (t in (3, 7, 8, 10, 12, 13))
        assert separated == (F(down(lower)) > F(up(upper)))
        tally[separated] += 1
        if mat == 'analytic' and t in (8,12):
            value = data[key][1]['Limit'][1]
            name = 'outgoing' if edge == 'out' else 'incoming'
            row = f'| {t} s | {name} | {down(lower)} | {up(upper)} | {value:.9f} |'
            assert text.count(row) == 1
    assert tally == {True:36, False:18}
    assert 'other 18 comparisons' in text


def run():
    text = (HERE/'Normals.md').read_text()
    data = parse((HERE/'scores.txt').read_text())
    check(text, data)
    path = HERE.parent/'PAPER.md'
    paper = (path if path.exists() else HERE.parent/'Manuscript.md').read_text()
    paragraph, = [p for p in paper.splitlines() if 'hodge/Normals.md' in p]
    assert '0.004738 and 0.003781 RMS' in paragraph and 'below 0.001716' in paragraph
    for key, low, high, _ in rows(data):
        if key[:2] == (12,'analytic'):
            assert high < F('0.001716')
            assert low >= F('0.004738' if key[-1] == 'out' else '0.003781')
    for line in text.splitlines():
        if line.startswith(('| 12 s |', '| 8 s |')):
            rejected(check, text.replace(line, ''), data)
    f = F(1,100)
    independent(f, floor(f))
    rejected(independent, f, floor(f)*2)
    e = [F(0)]*412
    w = np.zeros(192)
    w[0] = 1.
    e[0], e[1], e[208], e[220] = F(1), F(-1), F(-1), F(1)
    certify_floor(e, w, F(98,1000))
    rejected(certify_floor, e, w, F(99,1000))
    rejected(certify_floor, e, -w, F(1,100))
    rejected(certify_floor, e, w*0, F(1,100))
    origin = (F(0), F(0))
    assert chord_upper(origin, (F(4,3), F(0))) == 4*Q//5
    assert chord_upper(origin, origin) == 0
    rejected(chord_upper, (F(1), F(2)), (F(-1), F(-2)))
    print('PASS 54 bound rows, four manuscript rows and invalid certificates')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
