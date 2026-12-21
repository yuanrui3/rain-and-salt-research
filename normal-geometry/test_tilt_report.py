"""Construct level sequences without reading the stamp."""
from math import pi
from tilt_report import report


def check():
    header = 'width intervals samples B largest x y z polygon upper verdict'
    def trial(n, count, peak, tag):
        upper = peak + 1e-13 + 5*.0001*(pi/(2*n))**2/8
        return f'5 {n} {count} 0.0001 {peak} 0 0 1 {peak} {upper} {tag}'
    one = trial(16,1025,-2e-7,'unresolved')
    two = trial(32,1250,-2e-7,'win')
    point = '0 16 1025 0 0.0001 0 0 1 0.0001 0.0001000000001 witness'
    text = '\n'.join([header,one,two,point])
    doc = report(text)
    assert 'entire restricted domain' in doc and 'At least one upward' in doc
    zero = '5 16 1025 0 0 0 0 1 0 1e-13 unresolved'
    assert 'comparison unresolved' in report('\n'.join([header,zero,point]))
    for bad in (text.replace(two+'\n',''), text.replace('1250','1025'),
                text.replace(' 0 0 1 ', ' 0 0 -1 '), text.replace('witness','win'),
                text.replace('1250','999999'), text+'\n'+point):
        try:
            report(bad)
        except ValueError:
            continue
        raise AssertionError('invalid levels accepted')
    print('PASS tilt report, skipped cells, guard, stopping rules and verdicts')


if __name__ == '__main__':
    check()
