"""Paired Brier sensitivity to unconstrained missing glass labels, offline only."""
from fractions import Fraction as F


def _table(rows):
    out = {}
    for key, value in rows:
        if (type(key) is not tuple or len(key) != 2 or
                any(type(x) is not str or not x.strip() for x in key) or key in out):
            raise ValueError('unique (component, slot) strings required')
        out[key] = value
    return out


def sensitivity(roster, candidate, comparator, reference):
    """Rows are ((component, slot), value). Ready flags are fixed before scoring."""
    ready, a, b, y = map(_table, (roster, candidate, comparator, reference))
    if not ready or ready.keys() != a.keys() or ready.keys() != b.keys() or ready.keys() != y.keys():
        raise ValueError('incomplete roster')
    groups = {}
    for key, use in ready.items():
        if type(use) is not bool:
            raise ValueError('ready flag')
        label = y[key]
        if label is not None and (type(label) is not int or label not in (0, 1)):
            raise ValueError('reference')
        row = groups.setdefault(key[0], [0, 0, 0, F(), F(), F()])
        row[0] += 1
        if not use:
            if a[key] is not None or b[key] is not None:
                raise ValueError('prediction without input')
            continue
        if any(type(v) not in (int, F) or not 0 <= v <= 1 for v in (a[key], b[key])):
            raise ValueError('exact probabilities required')
        row[1] += 1
        choices = (0, 1) if label is None else (label,)
        diff = [(a[key] - b[key]) * (a[key] + b[key] - 2*t) for t in choices]
        row[3] += min(diff)
        row[4] += max(diff)
        if label is not None:
            row[2] += 1
            row[5] += diff[0]
    def mean(col, denom):
        if any(not row[denom] for row in groups.values()):
            return None
        return sum(row[col] / row[denom] for row in groups.values()) / len(groups)
    return ({name: tuple(row[:3]) for name, row in groups.items()},
            mean(5, 2), mean(3, 1), mean(4, 1))
