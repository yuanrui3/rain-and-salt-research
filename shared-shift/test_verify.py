"""Test the report reader without any measured or fitted field."""
from readout import readout
from verify import check, table


def run():
    partial = ['----','+?0-','--++','++--']
    bins = {d:{p:4**d for p in partial} for d in (8,12)}
    text = 'origin +++-\ndepth partial_pattern cells\n'
    for d,row in bins.items():
        text += ''.join(f'{d} {key} {n}\n' for key,n in row.items())
    text += readout(bins)
    origin, records = check(text)
    assert origin == '+++-'
    output = table(records)
    assert '| Both times and channels | 25.000% | 0.000% |' in output
    assert '| Both channels at 8 s | 50.000% | 25.000% to 50.000% |' in output
    assert '| Both channels at 12 s | 50.000% | 25.000% |' in output
    for bad in (text.replace('----','++++',1),text.replace('present','absent',1),
                text.replace('+?0-','+?+-',1),text+text.splitlines()[-1]+'\n',
                '\n'.join(text.splitlines()[:-1])):
        assert bad!=text
        try:
            check(bad)
        except AssertionError:
            continue
        raise AssertionError('invalid counts accepted')
    print('PASS independent pattern completion, projections and rejected report changes')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
