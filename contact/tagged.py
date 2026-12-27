"""Known deletion and the information in a single site tag."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from identity import S, SHIFTS, make, words


def observe(matrix):
    # Rows are visits. The last entry is the designated location.
    full = tuple(tuple(sorted(row)) for row in matrix)
    reduced = tuple(tuple(sorted(row[:-1])) for row in matrix)
    tag = tuple(row[-1] for row in matrix)
    return full, reduced, tag


def recover(full, reduced):
    out = []
    for a, b in zip(full, reduced, strict=True):
        diff = Counter(a)
        diff.subtract(b)
        if min(diff.values(), default=0) < 0 or sum(diff.values()) != 1:
            raise ValueError('Expected exactly one omission')
        out.append(next(diff.elements()))
    return tuple(out)


def add(reduced, tag):
    return tuple(tuple(sorted((*v, t))) for v, t in zip(reduced, tag, strict=True))


def cost(source, target):
    choices = defaultdict(set)
    for k, v in source.items():
        choices[v].add(target[k])
    n = max(map(len, choices.values()))
    witness = next(((i, j) for i, j in combinations(sorted(source), 2)
                    if source[i] == source[j] and target[i] != target[j]
                    and len(choices[source[i]]) == n), None)
    return n, (n-1).bit_length(), witness


def example(root):
    assert S == (0, 1, 4, 7, 11, 13)
    rows, _ = make(root, 100)
    full, reduced, tagged = {}, {}, {}
    for d, series in zip(SHIFTS, words(rows, 2, -2), strict=True):
        a, b, t = observe(tuple(zip(*(site[::-1] for site in series))))
        assert recover(a, b) == t and add(b, t) == a
        full[d], reduced[d], tagged[d] = a, b, (b, t)
    return full, reduced, tagged


def report(full, reduced, tagged):
    joint = list(zip(full.values(), reduced.values(), strict=True))
    print('full reduced joint tagged', len(set(full.values())), len(set(reduced.values())),
          len(set(joint)), len(set(tagged.values())))
    for x, y in ((full, reduced), (reduced, full)):
        size, bits, pair = cost(x, y)
        print('choices bits witness', size, bits, pair)
        if pair:
            for i in pair:
                print(i, 'full', tuple(map(sum, full[i])), 'reduced', tuple(map(sum, reduced[i])),
                      'tag', tagged[i][1])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report(*example(Path(__file__).resolve().parents[1]))
