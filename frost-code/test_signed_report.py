"""Verify printed witnesses by scalar distances and the real packed stream."""
from math import dist
from pathlib import Path
from audit import reconstruct, residuals
from test_stream import encode, decode

HERE = Path(__file__).resolve().parent


def close(x, y):
    assert abs(x-y) < 1e-12, (x, y)


def check():
    lines = iter((HERE/'signed.txt').read_text().splitlines())
    text = (HERE/'SignedResults.md').read_text()
    threshold = 1/255
    close(float(next(lines).split()[1]), threshold)
    assert f'**{1000*threshold:.6f}**' in text
    labels = decode(encode(range(218)), 218)
    assert len(set(labels)) == 109
    for mode, name in [('neural', 'Neural'), ('reference', 'Analytic')]:
        data = reconstruct(residuals(mode), 1.).tolist()
        assert next(lines).split()[0] == mode
        # Compare all 109 distinct decoded outputs. The separation uses
        # a maximum over sites and metrics inside the minimum over pairs.
        distinct = sorted(set(labels))
        closest = min(max(max(abs(a[3]-b[3]), dist(a[:3], b[:3]))
                          for a, b in zip(data[i], data[j], strict=True))
                      for index, i in enumerate(distinct) for j in distinct[:index])
        close(closest, abs(data[0][1][3]-data[2][1][3]))
        chord = max(dist(a[:3], b[:3]) for i, r in enumerate(labels)
                    for a, b in zip(data[i], data[r], strict=True))
        close(chord, dist(data[1][11][:3], data[0][11][:3]))
        spans = []
        for site in range(16):
            errors = [data[r][site][3]-data[i][site][3] for i, r in enumerate(labels)]
            assert max(errors) == 0.
            spans.append(max(errors)-min(errors))
        span = max(spans)
        close(span, data[217][2][3]-data[216][2][3])
        assert closest > threshold and threshold/2 < span < threshold and 2*chord < threshold
        for method in ('original', 'independent'):
            label, *values = next(lines).split()
            assert label == method
            for printed, value in zip(values, (closest, span, 2*chord), strict=True):
                close(float(printed), value)
            assert next(lines) == 'even 0 2 1 rough'
            assert next(lines) == 'rough 0 217 2'
            assert next(lines) == 'normal 1 0 11'
        sampled = float(next(lines).split()[1])
        close(sampled, chord)
        assert next(lines) == 'lower109 True upper109 True exact109 True'
        row = ' | '.join(f'{1000*v:.6f}' for v in (closest, span, 2*chord, sampled))
        assert f'| {name} | {row} |' in text
    assert next(lines, None) is None
    print('PASS scalar separation, packed stream, residual signs, witnesses and both report rows')


if __name__ == '__main__':
    check()
