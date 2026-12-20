"""Independently validate pair identities before fitting or aggregating a deletion."""
from collections import Counter
from operator import index


def require(condition, label):
    if not condition:
        raise ValueError(label)


def labels(strata):
    """Reconstruct cyclic fold membership in a single pass over pair identities."""
    seen = Counter()
    result = []
    for key in strata:
        result.append(seen[key] % 4)
        seen[key] += 1
    require(len(seen) == 10 and min(seen.values()) >= 4, 'strata')
    require(Counter(result) == {0: 45, 1: 42, 2: 39, 3: 38}, 'fold sizes')
    return tuple(result)


def validate(folds, omitted, splits):
    """Require all identities in original order. Fold labels refer to the full sample."""
    dropped = index(omitted)
    require(0 <= dropped < len(folds), 'omission index')
    require(set(folds) == set(range(4)), 'fold labels')
    keep = tuple(i for i in range(len(folds)) if i != dropped)
    used = set()
    predicted = Counter()
    for number, train, score in splits:
        f = index(number)
        require(f in range(4) and f not in used, 'duplicate or unknown fold')
        used.add(f)
        fit = tuple(map(index, train))
        test = tuple(map(index, score))
        require(fit and fit == tuple(i for i in keep if folds[i] != f), 'training indices')
        require(test and test == tuple(i for i in keep if folds[i] == f), 'scoring indices')
        predicted.update(test)
    require(used == set(range(4)), 'missing fold')
    require(predicted == Counter(keep), 'case coverage')


def test():
    sizes = (16,16,16,17,17,17,18,18,18,11)
    strata = [k for k, size in enumerate(sizes) for _ in range(size)]
    expected = tuple(i % 4 for size in sizes for i in range(size))
    assert labels(strata) == expected
    # Four invented folds. Removing index 2 changes three training sets.
    example = (0, 1, 2, 3, 0, 1, 2, 3)
    splits = [(0, (1,3,5,6,7), (0,4)),
              (1, (0,3,4,6,7), (1,5)),
              (2, (0,1,3,4,5,7), (6,)),
              (3, (0,1,4,5,6), (3,7))]
    validate(example, 2, splits)
    bad = [
        (example, 2, splits[:-1], 'missing fold'),
        (example, 2, splits+splits[:1], 'duplicate or unknown fold'),
        (example, 8, splits, 'omission index'),
        (example, 2, [(0, (1,2,3,5,6,7), (0,4))]+splits[1:], 'training indices'),
        (example, 2, [(0, (0,3,5,6,7), (0,4))]+splits[1:], 'training indices'),
        (example, 2, [(0, (1,3,5,6,7), (0,0))]+splits[1:], 'scoring indices'),
        ((1,0,2,3,0,1,2,3), 2, splits, 'training indices'),
    ]
    for folds, omitted, rows, reason in bad:
        try:
            validate(folds, omitted, rows)
        except ValueError as error:
            assert str(error) == reason
        else:
            raise AssertionError(reason)
    print('PASS four manufactured folds and seven partition faults')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
