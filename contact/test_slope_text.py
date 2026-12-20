"""Keep the written totals and lists of remaining locations tied to the report."""
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check(rows, text):
    tally = Counter()
    locations = {}
    for line in rows:
        tag,*data = line.split()
        if tag == 'case':
            e,x,a,b,old,additional,status = data
            label = additional if old == 'unresolved' else old
            tally[status,label] += 1
            if status == 'open':
                locations.setdefault((e,a,b),[]).append(int(x))
    assert sum(tally.values()) == 312
    assert sum(v for (s,_),v in tally.items() if s in ('positive','zero','open')) == 65
    names = {'agrees':'Both rules', 'original':'Containment only',
             'zero':'One zero diameter', 'positive':'Two positive diameters', 'open':'Neither'}
    for status, name in names.items():
        values = [str(tally[status,label]) for label in ('smaller','equal','larger','unresolved')]
        assert '| '+' | '.join([name,*values])+' |' in text.splitlines()
    found = {}
    for line in text.splitlines():
        if line.startswith('| ') and ' versus ' in line:
            pair, e, xs = [s.strip() for s in line.split('|')[1:-1]]
            a,b = pair.lower().split(' versus ')
            assert (e,a,b) not in found
            found[e,a,b] = [int(x) for x in xs.replace('−','-').split(',')]
    assert found == locations


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    rows = (HERE/'slope.txt').read_text().splitlines()
    text = (HERE/'SlopeResults.md').read_text()
    check(rows,text)
    try:
        check(rows,text.replace('| Two positive diameters |','| Removed |'))
    except AssertionError:
        print('PASS aggregate table, residual locations and rejected change')
    else:
        raise AssertionError('changed summary accepted')
