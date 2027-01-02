"""Audit declared recorded evidence for an offline forecast. No model or log reader."""
from dataclasses import dataclass
from graphlib import TopologicalSorter
from typing import Optional


@dataclass(frozen=True)
class Input:
    name: str
    kind: str
    parents: tuple = ()
    captured_ms: Optional[int] = None
    available_ms: Optional[int] = None


@dataclass(frozen=True)
class Evidence:
    direct: frozenset
    recorded: frozenset
    future: frozenset
    delayed: frozenset
    latest_ms: int
    wait_ms: int


def _name(s):
    return type(s) is str and bool(s.strip())


def _time(t):
    return type(t) is int and t >= 0


def audit_inputs(nodes, target, cutoff_ms):
    """Fixed inputs are trusted constants. Derived nodes must list every parent."""
    if not _name(target) or not _time(cutoff_ms):
        raise ValueError('invalid target or cutoff')
    index = {}
    for item in nodes:
        if type(item) is not Input or not _name(item.name) or item.name in index:
            raise ValueError('each node requires a unique name')
        if type(item.kind) is not str or item.kind not in ('recorded', 'fixed', 'derived'):
            raise ValueError('unrecognized node kind')
        edges = item.parents
        if (type(edges) is not tuple or not all(map(_name, edges)) or
                len(set(edges)) != len(edges) or bool(edges) != (item.kind == 'derived')):
            raise ValueError('invalid parent list')
        a, b = item.captured_ms, item.available_ms
        if item.kind == 'recorded':
            if not (_time(a) and _time(b) and a <= b):
                raise ValueError('recorded inputs require comparable ordered clocks')
        elif a is not None or b is not None:
            raise ValueError('only recorded observations carry evidence times')
        index[item.name] = item
    if target not in index or index[target].kind != 'derived':
        raise ValueError('unknown or non-derived target')
    graph = {key: node.parents for key, node in index.items()}
    if any(parent not in index for edges in graph.values() for parent in edges):
        raise ValueError('missing parent')
    # Forward pass over the declared graph. CycleError is a ValueError.
    sources = {}
    for name in TopologicalSorter(graph).static_order():
        node = index[name]
        if node.kind == 'recorded':
            sources[name] = frozenset((name,))
        else:
            sources[name] = frozenset().union(*(sources[p] for p in node.parents))
    records = sources[target]
    if not records:
        raise ValueError('target has no recorded evidence')
    direct = frozenset(p for p in graph[target] if index[p].kind == 'recorded')
    future = frozenset(p for p in records if index[p].captured_ms > cutoff_ms)
    delayed = frozenset(p for p in records - future if index[p].available_ms > cutoff_ms)
    latest = max(index[p].available_ms for p in records)
    return Evidence(direct, records, future, delayed, latest, max(0, latest-cutoff_ms))
