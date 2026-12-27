"""Independent FIFO expectations, confounded controls and crossed inputs."""
from copy import deepcopy
from itertools import product
from test_matched_views import example
from quartet import audit
from matched_views import validate_pair
from storage_control import fifo, validate_storage


def suffix(cap, writes):
    ids = [v for _, v in writes]
    events = [[t, v, ids[j-cap] if j >= cap else None] for j, (t, v) in enumerate(writes)]
    return dict(capacity=cap, events=events, residents=ids[-cap:])


def fixture(levels=(8,)):
    plan, first, second = example(all_sites=True)
    traffic = [[1200, 'one'], [1800, 'two'], [1800, 'three']]
    writes = [[[900,'trace'], *traffic], traffic]
    plan['storage'] = dict(capacities=list(levels), writes=writes, trace='trace')
    packets = []
    for cap in levels:
        a, b = deepcopy((first, second))
        for run in a+b:
            run['storage'] = suffix(cap, writes[run['branch']])
        packets.append(dict(capacity=cap, first=a, second=b))
    return plan, packets


def invalid(p, runs):
    result = validate_storage(p, runs)
    assert result['status'] == 'invalid', result


def controls():
    for fault in ('capacity', 'time', 'extra', 'victim'):
        p, runs = fixture((2,))
        a, b = runs[0]['first'], runs[0]['second']
        for run in a+b:
            if run['schedule'] == 0:
                continue
            data = deepcopy(p['storage']['writes'][run['branch']])
            if fault == 'time':
                data[-1][0] += 1
            if fault == 'extra':
                data.append([1800,'extra'])
            run['storage'] = suffix(8 if fault == 'capacity' else 2, data)
            if fault == 'victim':
                run['storage']['events'][-1][-1] = 'wrong'
        assert audit(p, a)['a'][2]
        assert validate_pair(p, a, b)['status'] == 'matched'
        invalid(p, runs)
        print(fault, 'original checks unchanged, storage rejected')
    p, runs = fixture((8,2))
    p['updates'] = [[3600],[3600]]
    for packet in runs:
        for run in packet['first']+packet['second']:
            run['updates'] = [3600]
    invalid(p, runs)


def main():
    controls()
    for size, cap in product(range(10), range(1, 10)):
        seq = [[i//3, str(i)] for i in range(size)]
        assert fifo(cap, seq, 4) == suffix(cap, seq)
    for bits in product((2,8), repeat=8):
        p, runs = fixture()
        for run, cap in zip(runs[0]['first']+runs[0]['second'], bits, strict=True):
            run['storage']['capacity'] = cap
        assert (validate_storage(p,runs)['status'] == 'checked') == (bits == (8,)*8)
    p, runs = fixture((8,2))
    for role in ('first', 'second'):
        for run in runs[1][role]:
            run['frame']['state'] = '9'*64
            next(x for x in run['frame']['anchors'] if x['id']=='a')['film'] = 0
        runs[1][role].reverse()
    result = validate_storage(p,runs[::-1])
    assert result['status'] == 'checked'
    low, high = (result['capacities'][k] for k in (2,8))
    assert low['retained'] == (False,False) and high['retained'] == (True,False)
    assert low['view']['sites']['a']['film'] == (0,)*4
    assert high['view']['sites']['a']['film'] == (1,0,1,0)
    assert low['view']['sites']['b']['complete'] and not low['view']['sites']['c']['complete']
    for where in ('run', 'frame'):
        bad = deepcopy(runs)
        row = bad[0]['first'][0]
        (row if where == 'run' else row['frame'])['capacity'] = 2
        invalid(p, bad)
    for field, bad_value in [('residents', []), ('capacity', True), ('events', None)]:
        bad = deepcopy(runs)
        bad[0]['first'][0]['storage'][field] = bad_value
        invalid(p, bad)
    bad = deepcopy(runs)
    bad[0]['first'][0]['storage']['events'][-2:] = reversed(bad[0]['first'][0]['storage']['events'][-2:])
    invalid(p, bad)
    invalid(p, runs[:1])
    invalid(p, runs[:1]*2)
    for field in ('storage','frame'):
        altered = deepcopy(runs)
        del altered[0]['second'][2][field]
        invalid(p, altered)
    dup = deepcopy(runs)
    dup[0]['second'][0] = dup[0]['second'][1]
    invalid(p, dup)
    change = deepcopy(runs)
    change[0]['second'][0]['frame']['state'] = '7'*64
    invalid(p, change)
    # Two tables of history contrasts indexed by schedule then capacity.
    schedule, capacity = ((1,1),(0,0)), ((1,0),(1,0))
    assert all(schedule[j][j] == capacity[j][j] for j in range(2))
    for col in range(2):
        assert schedule[1][col]-schedule[0][col] == -1
        assert capacity[1][col]-capacity[0][col] == 0
    print('PASS 256 label assignments, 90 FIFO histories and crossed controls')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
