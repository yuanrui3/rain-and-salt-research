"""Classify declared predictor evidence without reading any measured values."""
from dataclasses import dataclass
from graphlib import TopologicalSorter, CycleError

TASKS = ('forecast', 'replay', 'endpoint')
FORBIDDEN = 'forbidden'
KINDS = ('observation', 'state', 'forcing', 'weather_forecast', 'plan', 'target')


@dataclass(frozen=True)
class Source:
    name: str
    kind: str
    end: int
    available: int
    issued: int = None


@dataclass(frozen=True)
class Feature:
    name: str
    parents: tuple


@dataclass(frozen=True)
class Case:
    row: str
    partition: str
    history: str
    tray: str
    event_family: str
    camera_path: str


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def identifier(s):
    return isinstance(s, str) and bool(s) and s == s.strip()


def check_source(s):
    require(s.kind in KINDS, 'unknown source')
    require(type(s.end) is int and type(s.available) is int, 'clock')
    if s.kind in ('weather_forecast', 'plan'):
        require(type(s.issued) is int and s.issued <= min(s.end, s.available), 'issue time')
    else:
        require(s.issued is None and s.end <= s.available, 'observation time')


def level(s, origin, target):
    if s.kind == 'target' or s.end > target or s.available > target:
        return 3
    if s.kind in ('weather_forecast', 'plan'):
        return 0 if s.available <= origin else 3
    if s.available <= origin:
        return 0
    if s.kind == 'forcing':
        return 1
    if s.kind == 'state' and s.end == target:
        return 2
    return 3


def classify(records, roots, origin, target):
    """Return minimum task and the sorted names of all contributing sources."""
    require(type(origin) is int and type(target) is int and origin < target, 'window')
    require(isinstance(roots, tuple) and roots and all(map(identifier, roots)), 'roots')
    index, graph = {}, {}
    for rec in records:
        require(type(rec) in (Source, Feature), 'record type')
        require(identifier(rec.name) and rec.name not in index, 'identifier')
        index[rec.name] = rec
        if isinstance(rec, Source):
            check_source(rec)
            graph[rec.name] = ()
        else:
            p = rec.parents
            require(isinstance(p, tuple) and p and all(map(identifier, p)), 'dependencies')
            graph[rec.name] = p

    require(set(roots) <= index.keys() and
            all(dep in index for parents in graph.values() for dep in parents), 'missing')
    try:
        order = tuple(TopologicalSorter(graph).static_order())
    except CycleError:
        raise ValueError('cycle') from None

    active = set(roots)
    sources = []
    for key in reversed(order):
        if key in active:
            active.update(graph[key])
            if not graph[key]:
                sources.append(key)
    rank = max(level(index[key], origin, target) for key in sources)
    return (TASKS + (FORBIDDEN,))[rank], tuple(sorted(sources))


def enforce(records, roots, origin, target, claimed):
    require(claimed in TASKS, 'task')
    task, sources = classify(records, roots, origin, target)
    require(task != FORBIDDEN and TASKS.index(task) <= TASKS.index(claimed), 'future evidence')
    return task, sources


def check_transfer(cases):
    """Check supplied transfer groups, without inferring identities from rows."""
    seen, assigned = set(), {}
    for case in cases:
        require(type(case) is Case and identifier(case.row) and case.row not in seen, 'case')
        require(case.partition in ('train', 'development', 'test'), 'partition')
        seen.add(case.row)
        for field in ('history', 'tray', 'event_family', 'camera_path'):
            value = getattr(case, field)
            require(identifier(value), 'group')
            previous = assigned.setdefault((field, value), case.partition)
            require(previous == case.partition, 'split '+field)
    require(bool(seen), 'empty')
    return len(seen)
