"""Recover a site's possible crossing times from a coarsened observation record."""
from itertools import permutations, product

START = (3, 2, 1)
MODES = ('labelled', 'sorted', 'anchor2', 'sum', 'sparse')
CENSORED = 5


def observation(mode, t, row):
    if mode == 'labelled':
        return row
    if mode == 'sum':
        return sum(row)
    if mode == 'sparse' and t % 2:
        return None
    if mode in ('sorted', 'anchor2', 'sparse'):
        result = tuple(sorted(row))
        if mode == 'anchor2' and t == 2:
            result += (row[0],)
        return result
    raise ValueError('unrecognized mode')


def validate(mode, record):
    if mode not in MODES or not isinstance(record, tuple) or len(record) != 4:
        raise ValueError('mode and four visit slots required')
    for t, values in enumerate(record, 1):
        if mode == 'sum':
            if type(values) is not int or not 0 <= values <= 6:
                raise ValueError('invalid sum')
        elif mode == 'sparse' and t % 2:
            if values is not None:
                raise ValueError('unexpected sparse visit')
        else:
            n = 4 if mode == 'anchor2' and t == 2 else 3
            if not isinstance(values, tuple) or len(values) != n:
                raise ValueError('wrong row length')
            if any(type(x) is not int or not 0 <= x <= 3 for x in values):
                raise ValueError('invalid reading')
            if mode != 'labelled' and values[:3] != tuple(sorted(values[:3])):
                raise ValueError('unordered row')
            if n == 4 and values[-1] not in values[:3]:
                raise ValueError('invalid anchor')


def filter_codes(mode, record):
    """Keep just the current labelled state and earliest crossing so far."""
    validate(mode, record)
    states = {(START, CENSORED)}
    for t, reading in enumerate(record, 1):
        allowed = [row for row in product(range(4), range(3), range(2))
                   if observation(mode, t, row) == reading]
        states = {(row, min(code, t) if row[0] < 2 else code)
                  for row in allowed for prev, code in states
                  if all(new <= old <= new+1 for old, new in zip(prev, row))}
        if not states:
            raise ValueError('observation sequence is impossible')
    return {code for _, code in states}


def edges(left, right):
    """Keep only edges supported by a full one-to-one assignment."""
    permitted = set()
    for indices in permutations(range(3)):
        pairs = list(enumerate(indices))
        if all(left[i]-right[j] in (0, 1) for i, j in pairs):
            permitted.update(pairs)
    return permitted


def slot_codes(mode, record):
    if mode not in ('sorted', 'anchor2'):
        raise ValueError('matching requires a complete multiset at each visit')
    validate(mode, record)
    prev = START
    paths = {(0, CENSORED)}
    for t, row in enumerate(record, 1):
        links = edges(prev, row[:3])
        paths = {(j, t if first == CENSORED and row[j] <= 1 else first)
                 for i, first in paths for k, j in links if i == k
                 and (len(row) == 3 or row[j] == row[3])}
        if not paths:
            raise ValueError('no matching continues this path')
        prev = row[:3]
    return {first for _, first in paths}


def rank_codes(mode, record):
    """Infer how many sites leave each level without solving a matching."""
    if mode not in ('sorted', 'anchor2'):
        raise ValueError('all visit multisets are required')
    validate(mode, record)
    previous = START
    options = {(3, CENSORED)}
    for t, row in enumerate(record, 1):
        counts = {}
        for level in range(4):
            lost = (sum(v >= level for v in previous)
                    -sum(v >= level for v in row[:3]))
            fixed = previous.count(level)-lost
            if min(lost, fixed) < 0:
                raise ValueError('infeasible movement counts')
            counts[level] = fixed, lost
        options = {(v-drop, min(first, t) if v-drop <= 1 else first)
                   for v, first in options for drop in (0, 1)
                   if counts[v][drop] and (len(row) == 3 or v-drop == row[3])}
        if not options:
            raise ValueError('inconsistent identity')
        previous = row[:3]
    return {x for _, x in options}


def tests():
    # A drop from level 2 to 1 is individually permitted but would displace
    # the site already at level 1 when the entire multiset is unchanged.
    assert edges(START, (1, 2, 3)) == {(0, 2), (1, 1), (2, 0)}
    assert (1, 0) not in edges(START, (1, 2, 3))
    assert len(edges((2, 2, 2), (1, 2, 2))) == 9
    bad = [('bad', (None,)*4), ('labelled', (START,)*3),
           ('sorted', (START,)*4), ('sorted', ((0, 0, 0),)*4),
           ('anchor2', ((1, 2, 3), (1, 2, 3, 0), (1, 2, 3), (1, 2, 3))),
           ('sum', (True, 3, 3, 1)), ('sum', (3, 4, 5, 4)),
           ('sparse', (None, (0, 0, 0), None, (1, 2, 3))),
           ('labelled', ((2, 2, -1),)*4), ('labelled', ((3, 1, 2),)*4)]
    for mode, record in bad:
        algorithms = [filter_codes]
        if mode in ('sorted', 'anchor2'):
            algorithms.extend([slot_codes, rank_codes])
        for algorithm in algorithms:
            try:
                algorithm(mode, record)
            except ValueError:
                pass
            else:
                raise AssertionError((algorithm.__name__, mode, record))
    print('PASS matching, ties and malformed or impossible records')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    tests()
