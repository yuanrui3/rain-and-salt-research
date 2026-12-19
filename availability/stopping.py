"""Synthetic forecast input audit. See Stopping.md for the fixed design."""
from fractions import Fraction
from itertools import product


def prefix(stream, start):
    end = start + 30
    output = []
    for stamp, available, value in stream:
        if stamp < start and not output:
            continue
        if (stamp != start + len(output) or not stamp <= available <= end):
            raise ValueError("invalid prefix")
        output.append((stamp - start, value))
        if stamp == end:
            return tuple(output)
    raise ValueError("incomplete prefix")


class Guard:
    def __init__(self, rows, end):
        self.rows, self.end = rows, end

    def __iter__(self):
        for row in self.rows:
            if row[0] > self.end:
                raise AssertionError("read past cutoff")
            yield row

    def __len__(self):
        raise AssertionError("requested stream length")


def compare():
    records = []
    reference = tuple((i, 0) for i in range(31))
    for b, c, tail in product((1, 2, 3), range(40, 101), (58, 60, 62)):
        rows = [(s, s, int(s >= b + c)) for s in range(b + c + tail + 1)]
        early = prefix(Guard(rows, b + 30), b)
        assert early == reference
        future = rows[:]
        future[b + 31] = (b + 31, b + 31, 1)
        assert prefix(future, b) == early
        mask = [1] * len(rows) + [0] * (180 - len(rows))
        assert len(mask) == 180
        duration = rows[-1][0] - b
        padded = sum(mask) - 1 - b
        normalized = Fraction(30, duration)
        features = early, duration, padded, normalized
        predictions = 70, duration - 60, padded - 60, 30 / normalized - 60
        records.append((b, c, tail, features, predictions))
    for start, lag in product((1, 2, 3), (58, 60, 62)):
        group = [x for b, _, t, x, _ in records if b == start and t == lag]
        assert [len(set(column)) for column in zip(*group)] == [1, 61, 61, 61]
    return records


def controls():
    rows = [(s, s, 0) for s in range(50)]
    baseline = prefix(rows, 2)
    for patch in ([rows[5]], [rows[4], rows[4], rows[5]],
                  [rows[5], rows[4]], [(4, 33, 0), rows[5]]):
        modified = rows[:4] + patch + rows[6:]
        try:
            prefix(modified, 2)
        except ValueError:
            continue
        raise AssertionError("accepted invalid input")
    rows[32] = (32, 32, 1)
    assert prefix(rows, 2) != baseline


def report(records, central):
    subset = [row for row in records if not central or row[2] == 60]
    print("tail", "60" if central else "all", "records", len(subset))
    print("input distinct MAE_s exact max_s")
    for j, name in enumerate(("prefix", "end", "mask", "fraction")):
        distinct = len({x[j] for _, _, _, x, _ in subset})
        errors = [abs(y[j] - c) for _, c, _, _, y in subset]
        print(name, distinct, Fraction(sum(errors), len(errors)), errors.count(0), max(errors))


if __name__ == "__main__":
    controls()
    examples = compare()
    print("prefix, suffix, guard, clock and malformed input checks: zero violations")
    report(examples, False)
    report(examples, True)
