"""Check timing, feature lineage and physical groups using invented metadata."""
from collections import Counter
from dataclasses import replace
from itertools import product

from evidence import Case, Feature, Source, check_transfer, classify, enforce

LEVELS = ('forecast', 'replay', 'endpoint', 'forbidden')


def rejected(reason, fn, *args):
    try:
        fn(*args)
    except ValueError as error:
        if str(error) != reason:
            raise
    else:
        raise AssertionError(('accepted', reason))


def boundaries():
    # Prediction at 0, target at 2. Specify allowed sets directly on the grid.
    ticks = (-1, 0, 1, 2, 3)
    counts = Counter()
    historic = {(-1, -1), (-1, 0), (0, 0)}
    forced = historic | {(-1, 1), (-1, 2), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)}
    # historic has (end, release), so use its first element as the issue time.
    planned = {(end, release, issue) for issue, release in historic
               for end in (-1, 0, 1, 2) if end >= issue}
    for kind in ('state', 'observation', 'forcing', 'target', 'plan', 'weather_forecast'):
        future = kind in ('plan', 'weather_forecast')
        for end, release, issue in product(ticks, ticks, ticks if future else (None,)):
            record = Source('x', kind, end, release, issue)
            args = ([record], ('x',), 0, 2)
            if future and (issue > end or issue > release):
                rejected('issue time', classify, *args)
                counts['invalid'] += 1
                continue
            if not future and end > release:
                rejected('observation time', classify, *args)
                counts['invalid'] += 1
                continue
            expected = 'forbidden'
            if future and (end, release, issue) in planned:
                expected = 'forecast'
            if not future and kind != 'target' and (end, release) in historic:
                expected = 'forecast'
            elif kind == 'forcing' and (end, release) in forced:
                expected = 'replay'
            elif kind == 'state' and (end, release) == (2, 2):
                expected = 'endpoint'
            assert classify(*args) == (expected, ('x',))
            for i, task in enumerate(LEVELS[:3]):
                if expected in LEVELS[:i+1]:
                    assert enforce(*args, task)[0] == expected
                else:
                    rejected('future evidence', enforce, *args, task)
            counts[expected] += 1
    assert sum(counts.values()) == 350
    print('grid', sum(counts.values()), *(f'{k}={counts[k]}' for k in (*LEVELS, 'invalid')))


def subsets(n):
    return [tuple(i for i in range(n) if mask & (1 << i)) for mask in range(1, 1 << n)]


def graphs():
    # Each source has a distinct minimum task. Expand sets in forward order,
    # independently of the checker's backwards traversal.
    sources = (Source('a', 'plan', 2, 0, -1), Source('b', 'forcing', 1, 1),
               Source('c', 'state', 2, 2), Source('d', 'target', 2, 2))
    ids = 'abcdefg'
    checked, extensions = 0, 0
    counts = Counter()
    for first, second in product(subsets(4), subsets(5)):
        ranks = {}
        for last in subsets(6):
            known = [{i} for i in range(4)]
            records = list(sources)
            for name, parents in zip('efg', (first, second, last)):
                known.append(set().union(*(known[i] for i in parents)))
                records.append(Feature(name, tuple(ids[i] for i in parents)))
            task, used = classify(reversed(records), ('g',), 0, 2)
            assert used == tuple(ids[i] for i in sorted(known[-1]))
            assert task == LEVELS[max(known[-1])]
            ranks[frozenset(last)] = LEVELS.index(task)
            checked += 1
            counts[task] += 1
        for original, rank in ranks.items():
            for added in set(range(6))-original:
                assert ranks[original | {added}] >= rank
                extensions += 1
    assert checked == 15*31*63 and extensions == 15*31*6*31
    print('graphs', checked, *(f'{k}={counts[k]}' for k in LEVELS))
    print('added_final_dependency', extensions, 'weaker', 0)


def examples():
    start = Source('initial', 'state', -1, 0)
    weather = Source('forecast', 'weather_forecast', 2, 0, -1)
    action = Source('defrost', 'plan', 2, 0, 0)
    actual = Source('realized', 'forcing', 2, 2)
    final = Source('measured_cover', 'state', 2, 2)
    image = Source('score_image', 'target', 2, 2)
    delayed = Source('delayed', 'observation', 0, 1)
    midway = Source('midway', 'state', 1, 1)
    update = Source('revision', 'weather_forecast', 2, 1, 1)
    records = [start, weather, action, actual, final, image, delayed, midway, update,
               Feature('latent', ('initial', 'forecast', 'defrost')),
               Feature('computed_mask', ('latent',)),
               Feature('weather_summary', ('realized',)),
               Feature('measured_mask', ('measured_cover',)),
               Feature('proxy', ('score_image',))]
    for feature, expected in [('computed_mask', 'forecast'), ('weather_summary', 'replay'),
                              ('measured_mask', 'endpoint'), ('proxy', 'forbidden'),
                              ('midway', 'forbidden'), ('delayed', 'forbidden'),
                              ('revision', 'forbidden')]:
        task, sources = classify(records + [Feature('render', ('latent', feature))],
                                 ('render',), 0, 2)
        assert task == expected
        print('example', feature, task, ','.join(sources))
    assert classify(records, ('latent', 'weather_summary', 'measured_mask'), 0, 2)[0] == 'endpoint'
    faults = [('identifier', [start]), ('identifier', [Source('', 'state', 1, 1)]),
              ('unknown source', [replace(start, name='bad', kind='label')]),
              ('clock', [replace(start, name='bad', end=False)]),
              ('clock', [replace(start, name='bad', available=0.5)]),
              ('issue time', [replace(action, name='bad', issued=None)]),
              ('observation time', [replace(start, name='bad', issued=-1)]),
              ('dependencies', [Feature('a', ())]), ('missing', [Feature('a', ('z',))]),
              ('cycle', [Feature('a', ('b',)), Feature('b', ('a',))])]
    for reason, extra in faults:
        rejected(reason, classify, records + extra, ('latent',), 0, 2)
    rejected('missing', classify, records, ('x',), 0, 2)
    rejected('window', classify, records, ('latent',), 2, 2)
    rejected('roots', classify, records, (), 0, 2)
    rejected('task', enforce, records, ('latent',), 0, 2, 'other')
    print('structural_rejections', len(faults)+4)


def splits():
    first = Case('a', 'train', 'h1', 't1', 'e1', 'c1')
    sibling = replace(first, row='b')
    other = Case('c', 'test', 'h2', 't2', 'e2', 'c2')
    assert check_transfer([first, sibling, other]) == 3
    events = 0
    for left, right in product(('train', 'development', 'test'), repeat=2):
        if left == right:
            continue
        for key in ('history', 'tray', 'event_family', 'camera_path'):
            collision = replace(other, partition=right, **{key: getattr(first, key)})
            rejected('split '+key, check_transfer, [replace(first, partition=left), collision])
            events += 1
    rejected('empty', check_transfer, [])
    rejected('case', check_transfer, [first, first])
    rejected('group', check_transfer, [replace(first, tray='')])
    rejected('partition', check_transfer, [replace(first, partition='other')])
    print('group_collisions', events, 'malformed_splits', 4)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    boundaries()
    graphs()
    examples()
    splits()
    print('PASS metadata only')
