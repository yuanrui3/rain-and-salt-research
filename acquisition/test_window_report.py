"""Fabricated scores only. No history computation or reading outcomes."""
from window_report import report,example_rows
from window_figure import figure,ET


def example():
    rows = []
    for m in ('reference','neural'):
        for k in (2,3,4,5,6,7,9,10,11,12,13,14):
            for h in (0,90,120):
                for target in ('close','matching'):
                    primary = 0 if h==120 and target=='close' else 4
                    p = primary**2//16
                    pooled = 2 if h==120 and target=='matching' else 1
                    rows.append(f'{m} {k} {h} {target} {primary} {pooled} {pooled**2-p} 0 0 {p}')
            rows.append(m+' '+str(k)+' directions lower tie tie higher')
        rows.append(m+' interaction 0 12 0 0 0 0 0 0 0')
        rows.append(m+' pooled 0 0 0 0 0 12 0 0 0')
        rows.append(m+' original 0 0 0 12')
    return '\n'.join(rows)


def test():
    data = example()
    text = report(data)
    assert example_rows(data).splitlines()==[
        '| Closing instant | 4000.00000 | 0.00000 | 1000.00000 | 1000.00000 |',
        '| Matching exposure | 4000.00000 | 4000.00000 | 1000.00000 | 2000.00000 |']
    cells = [n.text for n in ET.fromstring(figure(data)) if n.text and n.text.isdigit()]
    assert cells==(['0','12','0','0','0','0','0','0','0']+
                   ['0','0','0','0','0','12','0','0','0'])*2
    assert '| Neural | interaction | lower | 0 | 12 | 0 |' in text
    assert '| Analytic | pooled | tie | 0 | 0 | 12 |' in text
    assert '| Neural | 0 | 0 | 0 | 12 |' in text
    for a,b in [('lower tie','lower lower'),(' 2 90',' 8 90'),('0 0 0 12','0 0 1 11'),
                ('4 1 0 0 0 1','4 1 1 0 0 0'),('4 2 3','4 2 2'),('4 2 3','4 -2 3'),
                ('4 2 3','4 NaN 3'),('4 1 0 0 0 1','0 1 0 0 0 1'),
                ('interaction 0 12','interaction 12 0'),(' 0 matching',' 0 close')]:
        assert a in data
        try:
            report(data.replace(a,b,1))
        except AssertionError:
            continue
        raise AssertionError('invalid result accepted')


if __name__=='__main__':
    test()
    print('PASS invented records and ten corrupted archives')
