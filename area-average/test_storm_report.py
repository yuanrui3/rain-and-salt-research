"""Require rejection of altered records from each lamp group and setting."""
from pathlib import Path
from verify_storm import parse


def run():
    original = Path(__file__).with_name('storm.txt').read_text().splitlines()
    count = 0
    for i,row in enumerate(original):
        s = row.split()
        if s[1]=='precision':
            continue
        if s[0]=='score' and not (s[5] in ('plane','outside','3','12') and s[3]=='main'):
            continue
        if s[0]=='change' and s[3]!='main':
            continue
        r = original.copy()
        if s[0]=='change':
            s[-1] = 'down' if s[-1]=='up' else 'up'
        else:
            s[-1] = '-5'
        r[i] = ' '.join(s)
        try:
            parse('\n'.join(r))
        except AssertionError:
            count += 1
        else:
            raise AssertionError(row)
    assert count==65
    print('PASS',count,'rejected lighting record mutations')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
