"""Post hoc reference identity sensitivity on the original training probes."""
from pathlib import Path
import math
import numpy as np
import transfer as t


def geometry():
    result = []
    for phase, uv in enumerate(t.base.trial.pairs.coordinates()):
        assert uv.shape == (64, 2)
        dist = np.linalg.norm(uv[:, None] - uv[None, :], axis=-1)
        np.fill_diagonal(dist, np.inf)
        nearest = dist.argmin(1)
        scalar = [min((math.dist(u, v), j) for j, v in enumerate(uv) if j != i)[1]
                  for i, u in enumerate(uv)]
        assert np.array_equal(scalar, nearest)
        pairs = [(i, j) for i, j in enumerate(nearest) if i < j and nearest[j] == i]
        assert len(set(sum(pairs, ()))) == 2 * len(pairs)
        i, j = np.array(pairs).T
        print("phase", phase, len(i), f"{dist[i,j].min():.9f}", f"{dist[i,j].max():.9f}")
        result.append((i, j))
    assert len(result) == 4
    return result


def exchanges(pairs, selected):
    """Index of the target site for each prediction, shared across lights."""
    mapping = np.broadcast_to(np.arange(64), (512, 64)).copy()
    for phase, ((i, j), use) in enumerate(zip(pairs, selected)):
        phase_map = mapping[phase::4]
        phase_map[:, i] = np.where(use, j, i)
        phase_map[:, j] = np.where(use, i, j)
    assert np.all(np.sort(mapping, axis=1) == np.arange(64))
    return mapping


def erase(start, moves):
    if abs(start) <= t.EPS:
        return 0
    toward = moves if start < 0 else -moves
    # Largest cumulative change possible at every exact cardinality.
    best = np.full(len(moves) + 1, -np.inf)
    best[0] = 0.
    for x in toward:
        best[1:] = np.maximum(best[1:], best[:-1] + x)
    greedy = np.r_[0., np.cumsum(np.sort(toward)[::-1])]
    t.check(greedy, best)
    def first(gain):
        hits = np.flatnonzero(abs(start) - gain <= t.EPS)
        return int(hits[0]) if hits.size else "-"
    assert first(best) == first(greedy)
    return first(greedy)


def bounds(pairs, target, a, b, previous):
    assert a.shape == b.shape == target.shape
    assert a.shape[:2] == (512, 64) and a.shape[2] in (4, 8)
    loss_a, loss_b = abs(a - target), abs(b - target)
    t.check([loss_a.mean(), loss_b.mean()], previous)
    gap = loss_a - loss_b
    start = gap.mean()
    t.check(start, previous[0] - previous[1])
    def reindex(selected):
        idx = exchanges(pairs, selected)
        return target[np.arange(512)[:, None], idx]
    def score(q):
        return abs(a-q).mean() - abs(b-q).mean()
    none = [np.zeros(i.shape, dtype=bool) for i, _ in pairs]
    t.check(score(reindex(none)), start)
    other = reindex([~z for z in none])
    t.check(other.mean(axis=1), target.mean(axis=1))
    delta = (abs(a - other) - abs(b - other) - gap).sum(axis=2) / target.size
    # A pair changes exactly two sites. No selected pairs share a site.
    pieces = [delta[p::4, i] + delta[p::4, j] for p, (i, j) in enumerate(pairs)]
    fixed = [v.sum(axis=0) for v in pieces]
    moves = np.concatenate(fixed)
    t.check(start + moves.sum(), score(other))

    def endpoints(parts):
        values = []
        for sign in (-1, 1):
            selected = [sign * d > 0 for d in parts]
            value = start + sum(d[keep].sum() for d, keep in zip(parts, selected))
            t.check(value, score(reindex(selected)))
            values.append(value)
        return values
    lo, hi = endpoints(fixed)
    low, high = endpoints(pieces)
    assert low <= lo + t.EPS and high >= hi - t.EPS and lo <= start+t.EPS and start <= hi+t.EPS
    stable = (start < -t.EPS and hi < -t.EPS) or (start > t.EPS and lo > t.EPS)
    count = erase(start, moves)
    assert (count == "-") == stable
    return [start, lo, hi, low, high], stable, count


def run():
    pairs = geometry()
    rows = Path(__file__).with_name("transfer.txt").read_text().splitlines()[1:]
    prior = {tuple(v[1:5]): float(v[6]) for v in map(str.split, rows) if v[0] == "cell"}
    assert len(prior) == 36
    states = t.base.inputs()
    table = t.base.trial.fit(*t.base.trial.training())
    def signed(material):
        return t.checked_contrast(t.shade(material)[0])
    tests = [("material", arm, (arm, "neural"), (arm, "table")) for arm in t.ARMS]
    tests += [("forecast", mode, ("Combined", mode), ("WeatherFlag", mode)) for mode in t.MODES]
    print("step lights test condition known fixed_min fixed_max night_min night_max stable erase")
    for step in (2, 10):
        y = states[step]
        preds = dict(t.forecast(step, y), Replay=y)
        signals = {}
        for arm in t.ARMS:
            p = preds[arm]
            signals[arm, "analytic"] = signed(t.study.material(p, "reference"))
            signals[arm, "table"] = signed(t.base.trial.table_surface(p, t.study.IDS, table))
            signals[arm, "neural"] = signed(t.study.material(p, "neural"))
        for group, lamps in t.GROUPS.items():
            target = signals["Replay", "analytic"][..., lamps]
            for kind, name, left, right in tests:
                a, b = [signals[key][..., lamps] for key in (left, right)]
                earlier = [prior[(str(step), group) + key] for key in (left, right)]
                values, stable, count = bounds(pairs, target, a, b, earlier)
                print(step, group, kind, name, *(f"{x:.12f}" for x in values), stable, count)
    print("PASS geometry, known losses, trace totals, endpoint witnesses, containment and erasure counts")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions for this audit")
    run()
