"""Reconcile every case and direction in the table with its exact record."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check(text, rows):
    expected = set()
    for row in rows:
        _,x,mode,d,n,m,forward,back,status,*extra = row.split()
        name = mode.title()
        conclusion = 'Tie' if status == 'tie' else 'Unresolved'
        items = [x,name,d,n,m,forward,back,conclusion]
        expected.add('| '+' | '.join(items)+' |')
        if extra:
            assert f'{name} at {x} cm' in text
            assert f'[{extra[0]}, {extra[1]}]' in text
    lines = [s for s in text.splitlines() if s.startswith('| ') and ' | Other | ' not in s]
    assert len(lines) == len(expected) == 9 and set(lines) == expected


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    text = (ROOT/'CoverResults.md').read_text()
    rows = (ROOT/'cover.txt').read_text().splitlines()
    check(text,rows)
    for change in ('| yes |', '| Final |', '| Change |'):
        try:
            check(text.replace(change,'| altered |',1), rows)
        except AssertionError:
            continue
        raise AssertionError('altered result accepted')
    print('PASS nine rows, direction labels and three rejected edits')
