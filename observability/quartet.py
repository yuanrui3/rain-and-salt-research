"""Metadata check for two prescribed histories crossed with two update schedules."""
from validate import camera, inspect, name, number, require, vector

CELLS = ((0, 0), (1, 0), (0, 1), (1, 1))
VISIBLE = {'supported', 'zero_support'}


def clock(value):
    require(type(value) is int and value >= 0, 'invalid tick')
    return value


def physical(trace, end):
    """Merge equal adjacent forcing blocks, never merge or sort actions."""
    blocks = []
    last = 0
    for stop, label in trace['weather']:
        require(last < clock(stop) <= end, 'weather time')
        if blocks and blocks[-1][1] == label:
            blocks.pop()
        blocks.append((stop, name(label)))
        last = stop
    require(last == end, 'weather coverage')
    actions = tuple((clock(t), name(event)) for t, event in trace['actions'])
    require(all(t < end for t, _ in actions) and
            all(a[0] <= b[0] for a, b in zip(actions, actions[1:])), 'action time')
    return tuple(blocks), actions


def schedule(stops, end):
    ticks = tuple(clock(t) for t in stops)
    require(ticks and ticks[-1] == end and ticks[0] > 0 and
            all(a < b for a, b in zip(ticks, ticks[1:])), 'update clock')
    return ticks


def fixed(view):
    return (camera(view), number(view['stage_mm']), number(view['exposure_ev']),
            *(name(view[k]) for k in ('build', 'geometry', 'shader', 'surface', 'light')))


def audit(plan, runs):
    """One locked view and one method. Return all planned sites in fixed cell order."""
    end = clock(plan['end_s'])
    histories = [physical(t, end) for t in plan['histories']]
    schedules = [schedule(t, end) for t in plan['updates']]
    require(len(histories) == len(set(histories)) == 2, 'distinct histories')
    require(len(schedules) == len(set(schedules)) == 2, 'distinct schedules')
    hashes = [name(t['history']) for t in plan['histories']]
    require(len(set(hashes)) == 2, 'distinct history identifiers')
    sites = {name(k): vector(p, 3) for k, p in plan['sites'].items()}
    require(sites, 'empty anchor set')
    seen = {}
    common = fixed(plan['locked'])
    for run in runs:
        h, s = key = clock(run['branch']), clock(run['schedule'])
        require(key in CELLS and key not in seen, 'cell identity')
        require(name(run['reset']) == name(plan['reset']), 'reset')
        require(run['observations'] == [], 'additional observation')
        require(physical(run, end) == histories[h], 'changed physical history')
        require(schedule(run['updates'], end) == schedules[s], 'changed update times')
        frame = run['frame']
        _, points = inspect(frame)
        require(frame['history'] == hashes[h], 'history identifier')
        require(frame['time_s'] == end, 'assessment time')
        require(fixed(frame) == common, 'registration or rendering changed')
        require(points.keys() == sites.keys(), 'anchor identities')
        for k, (point, _) in points.items():
            require(vector(point['xyz_m'], 3) == sites[k], 'anchor position')
        seen[key] = points
    require(set(seen) == set(CELLS), 'missing cell')
    result = {}
    for k in sites:
        statuses = tuple(seen[c][k][1] for c in CELLS)
        support = tuple(seen[c][k][0]['film'] for c in CELLS)
        result[k] = (statuses, support, all(t in VISIBLE for t in statuses))
    return result
