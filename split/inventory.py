"""Reconcile a fixed source manifest before using any outcomes."""
from dataclasses import dataclass
from audit import DEMO, KEYS, audit, examples, fixture, names, scenarios


@dataclass(frozen=True)
class Inventory:
    complete: int
    absent: tuple
    partial: tuple
    missing: tuple

    @property
    def ready(self):
        return not self.missing


def sides(units):
    a = {u for u, (_, role) in units.items() if role == 'train'}
    b = {u for u, (_, role) in units.items() if role == 'test'}
    if not a or not b or len(a) + len(b) != len(units):
        raise ValueError('require two populated, fully assigned sides')
    return a, b


def reconcile(plan, received, required):
    """Return gaps only for a valid design and exact, distinct arrivals."""
    plan = tuple(plan)
    keys = names(required)
    units = examples(plan, required)
    sides(units)
    audit(plan, required)  # Check the signed-off inputs before reading arrivals.
    seen = {u: set() for u in units}
    for r in received:
        if type(r) is not dict or r.keys() != KEYS:
            raise ValueError('incorrect arrival schema')
        u, v = r['example'], r['variant']
        row = examples([r], [v])
        if u not in units or v not in keys or row[u] != units[u]:
            raise ValueError('unexpected identity, provenance or role')
        if v in seen[u]:
            raise ValueError('duplicate arrival')
        seen[u].add(v)
    absent = tuple(sorted(u for u in seen if not seen[u]))
    partial = tuple(sorted(u for u in seen if seen[u] and seen[u] != keys))
    missing = tuple(sorted((u, v) for u in seen for v in keys - seen[u]))
    return Inventory(len(units) - len(absent) - len(partial), absent, partial, missing)


def matching_size(edges):
    """One augmenting path search per left vertex. Small design diagnostic."""
    left, right = {}, {}
    for root in edges:
        queue, previous = [root], {}
        for u in queue:
            for v in edges[u]:
                if v in previous:
                    continue
                previous[v] = u
                if v in right:
                    queue.append(right[v])
                    continue
                while True:
                    u = previous[v]
                    right[v] = u
                    if u == root:
                        left[u] = v
                        break
                    left[u], v = v, left[u]
                break
            else:
                continue
            break
    return len(right)


def lost_counts(plan, required):
    """How many whole missing examples could conceal a fixed design conflict?"""
    units = examples(plan, required)
    a, b = sides(units)
    edges = {u: {v for v in b if units[u][0] & units[v][0]} for u in a}
    lower = matching_size(edges)
    best = None
    # If i and j survive, each of their neighbours must be absent.
    for i in a:
        for j in b - edges[i]:
            kept = {u: edges[u] - edges[i] for u in a if j not in edges[u]}
            forced = len(a) - len(kept) + len(edges[i])
            count = forced + matching_size(kept)
            if count == lower:
                return lower, count
            if best is None or count < best:
                best = count
    return lower, best


def patterns():
    for name, triples, _, _ in scenarios():
        if name in ('blocked', 'one_bridge'):
            roles = {i: 'train' if a < 2 else 'test' for i, (a, _, _) in enumerate(triples)}
            yield name, list(fixture(triples, roles))
    triples = [(k, k, k) for k in range(5)]
    roles = {k: 'train' if k < 2 else 'test' for k in range(5)}
    for name, parents in [('uneven', {0:['x'], 1:['y'], 2:['x','y'], 3:['x'], 4:['x']}),
                          ('complete', {k:['x'] for k in range(5)})]:
        yield name, list(fixture(triples, roles, parents))


if __name__ == '__main__':
    print('design examples conflicting_pairs unrestricted both_populated')
    for name, plan in patterns():
        units = examples(plan, DEMO)
        a, b = sides(units)
        count = sum(bool(units[i][0] & units[j][0]) for i in a for j in b)
        lower, both = lost_counts(plan, DEMO)
        print(name, len(units), count, lower, 'impossible' if both is None else both)
