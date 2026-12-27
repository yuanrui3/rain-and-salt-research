"""A prospective storage check around the two-role view comparison."""
from matched_views import match
from quartet import clock
from validate import name, require


def fifo(capacity, commands, end):
    require(type(capacity) is int and capacity > 0, 'capacity')
    require(type(commands) is list, 'commands')
    last = 0
    queue, history, seen = [], [], set()
    for pair in commands:
        require(type(pair) is list and len(pair) == 2, 'insertion')
        t, token = pair
        require(last <= clock(t) < end and name(token) not in seen, 'time or repeated token')
        seen.add(token)
        last = t
        victim = queue.pop(0) if len(queue) == capacity else None
        queue.append(token)
        history.append([t, token, victim])
    return dict(capacity=capacity, events=history, residents=queue)


def check_record(record, expected):
    require(type(record) is dict and record.keys() == expected.keys(), 'storage fields')
    require(type(record['capacity']) is int, 'logged capacity')
    require(type(record['events']) is list, 'event list')
    for entry in record['events']:
        require(type(entry) is list and len(entry) == 3, 'event format')
        clock(entry[0])
        name(entry[1])
        if entry[2] is not None:
            name(entry[2])
    require(record == expected, 'storage history')


def audit(plan, packets):
    """Each packet contains one capacity and both shader roles."""
    config = plan['storage']
    require(type(config) is dict and set(config) == {'capacities','writes','trace'}, 'plan fields')
    caps = config['capacities']
    require(type(caps) is list and len(caps) in (1, 2)
            and all(type(c) is int and c > 0 for c in caps)
            and len(set(caps)) == len(caps), 'capacity levels')
    writes = config['writes']
    require(type(writes) is list and len(writes) == 2, 'branch traffic')
    target = name(config['trace'])
    require(type(packets) is list and len(packets) == len(caps), 'packet count')
    out = {}
    for packet in packets:
        require(type(packet) is dict and set(packet) == {'capacity','first','second'}, 'packet fields')
        cap = packet['capacity']
        require(type(cap) is int and cap in caps and cap not in out, 'capacity identity')
        logs = [fifo(cap, seq, clock(plan['end_s'])) for seq in writes]
        left, right = packet['first'], packet['second']
        result = match(plan, left, right)
        for run in left + right:
            require('capacity' not in run and 'capacity' not in run['frame'], 'ambiguous capacity')
            check_record(run['storage'], logs[run['branch']])
        retained = tuple(target in log['residents'] for log in logs)
        out[cap] = dict(view=result, retained=retained)
    return out


def validate_storage(plan, packets):
    try:
        return dict(status='checked', capacities=audit(plan, packets))
    except (KeyError, TypeError, ValueError, ArithmeticError, AttributeError, IndexError) as exc:
        return dict(status='invalid', reason=str(exc))
