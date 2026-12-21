"""Known synthetic cases for the summary reader and outward rounding."""
from fractions import Fraction as F
from projection_report import interval, KEYS, rows, report


def check():
    assert interval((F(1,3), F(1,3))) == '[0.33333333, 0.33333334]'
    assert interval((F(0), F(1))) == '[0.00000000, 1.00000000]'
    raw = []
    for i, (step, model, material) in enumerate(KEYS):
        t = i % 3
        cross = t*t-2
        raw.append(f'cell {step} {model} normal {material} 1 1 {t} 1 1 {t*t} '
                   f'{cross} {t*t-1} {cross<0} {t<1} 0 512 0')
    text = '\n'.join(raw)
    data = rows(text)
    assert data[KEYS[0]][2] == '74.99%'
    assert data[KEYS[2]][2:4] == ('0.00%', '0.00%')
    assert [data[k][-1] for k in KEYS[:3]] == ['falls','unresolved','rises']
    output = report(text)
    assert 'increases in 2' in output and 'decreases in 3' in output
    assert 'unresolved in 3' in output
    for bad in (raw[:-1], raw+raw[:1], [s.replace('0 512 0','0 511 0') for s in raw],
                [s.replace('normal','roughness') for s in raw]):
        try:
            rows('\n'.join(bad))
        except ValueError:
            continue
        raise AssertionError('incomplete or repeated case accepted')
    print('PASS projection report fixtures, bounds and archive rejection')


if __name__ == '__main__':
    check()
