"""Validate every summary cell and every unresolved location in the write-up."""
from collections import defaultdict

from pathlib import Path

ROOT = Path(__file__).resolve().parent


def tables(lines):
    counts = defaultdict(dict)
    unproved = {}
    for line in lines:
        if not line.startswith('summary '):
            continue
        _, error, a, b, *values = line.split()
        key = (a.title()+' versus '+b.title(), error)
        assert key[1] not in counts[key[0]]
        counts[key[0]][key[1]] = ' / '.join(values[:4])
        if values[4] != '-':
            unproved[key] = values[4]
    return counts, unproved


def check(text, lines):
    counts, unproved = tables(lines)
    found, locations = set(), {}
    for line in text.splitlines():
        if not line.startswith('| ') or ' versus ' not in line:
            continue
        pair, *values = [v.strip() for v in line.split('|')[1:-1]]
        if pair == 'First versus second':
            assert values == ['e = 0', 'e = 1/4', 'e = 1', 'e = 4']
        elif len(values) == 4:
            assert pair not in found
            found.add(pair)
            assert values == [counts[pair][e] for e in ('0','1/4','1','4')]
        else:
            e, positions = values
            assert (pair,e) not in locations
            locations[pair,e] = positions.replace(' ', '').replace('−', '-')
    assert len(found) == len(counts) == 6 and found == set(counts)
    assert locations == unproved
    assert sum(sum(map(int,v.split(' / '))) for group in counts.values()
               for v in group.values()) == 312
    assert '| First versus second |' in text
    return sum(int(v.split(' / ')[3]) for group in counts.values() for v in group.values())


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    text = (ROOT/'RiskResults.md').read_text()
    lines = (ROOT/'risk.txt').read_text().splitlines()
    unresolved = check(text, lines)
    for changed in (text.replace('| Change versus Final |', '| Modified versus Final |'),
                    text.replace('e = 1/4', 'e = 2'),
                    text.replace('5 / 1 / 7 / 0', '7 / 1 / 5 / 0'),
                    text.replace('| Levels versus Final | 1 | 2 |', '| Levels versus Final | 1 | 3 |')):
        try:
            check(changed, lines)
        except (KeyError, AssertionError, ValueError):
            continue
        raise AssertionError('incorrect table accepted')
    print('PASS comparison table, unresolved positions and four rejected edits')
