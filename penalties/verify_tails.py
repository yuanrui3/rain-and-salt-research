"""Verify every tail by minimizing threshold excesses without sorting observations."""
from collections import Counter
from fractions import Fraction as Q
from math import sqrt
from pathlib import Path


def prefixes(values):
    # Binary floating-point magnitudes have power-of-two denominators.
    den = max(x.as_integer_ratio()[1] for x in values)
    ticks = [int(Q(v)*den) for v in values]
    assert all(Q(x, den) == v for x, v in zip(ticks, values, strict=True))
    hinges = {t: sum(max(0, x-t) for x in ticks) for t in set(ticks) | {0}}
    results = []
    for k in range(1, len(values)+1):
        # The largest minimizing breakpoint is the kth largest observation.
        total, neg = min((k*t+cost, -t) for t, cost in hinges.items())
        results.append((Q(total, den*k), Q(-neg, den)))
    for t, cost in hinges.items():
        reconstructed = max([0]+[k*(s*den-t) for k, (s, _) in enumerate(results, 1)])
        assert cost == reconstructed
    return results


def direction(x):
    if x == 0:
        return "zero"
    if abs(x)*10**9 <= 1:
        return "small"
    return "negative" if x < 0 else "positive"


def close(text, value):
    assert abs(float(text)-float(value)) <= 1e-12


def verify(lines, vectors):
    rows = iter(line.split() for line in lines)

    def take(*keys):
        item = next(rows)
        assert item[:len(keys)] == list(keys)
        return item[len(keys):]

    for name, high, low in vectors:
        n = len(high)
        assert len(low) == n
        h, l = prefixes(high), prefixes(low)
        gaps = [a[0]-b[0] for a, b in zip(h, l, strict=True)]
        counts = Counter(map(direction, gaps))
        full, tag, *nums = take("channel", name)
        def rms(values):
            return sqrt(sum(Q(v)**2 for v in values)/n)
        overall = rms(high)-rms(low)
        close(full, overall)
        assert tag == direction(overall)
        assert list(map(int, nums)) == [counts[c] for c in ("positive", "negative", "zero", "small")]

        for k, expected in enumerate(gaps, 1):
            value, label = take("tail", name, str(k))
            close(value, expected)
            assert label == direction(expected)
        for tag, x in (("min", min(gaps)), ("max", max(gaps))):
            value, = take("extreme", name, tag, str(1+gaps.index(x)))
            close(value, x)

        for which, x, other in (("high", max(gaps), l), ("low", min(gaps), h)):
            row = take("witness", name, which)
            if (which == "high" and x <= 0) or (which == "low" and x >= 0):
                assert row == ["none"]
                continue
            k, threshold, gap, label = row
            index = gaps.index(x)
            assert int(k) == index+1 and label == direction(x)
            t = other[index][1]
            close(threshold, t)
            def mean_excess(values):
                return sum(max(0, Q(value)-t) for value in values)/n
            delta = mean_excess(high)-mean_excess(low)
            close(gap, delta)
            assert delta*x > 0 and abs(delta)*n >= abs(x)*(index+1)
    assert next(rows, None) is None


if __name__ == "__main__":
    from tail_report import original
    verify(Path(__file__).with_name("tail_scores.txt").read_text().splitlines(), original())
    print("Verified every tail, breakpoint, sign and witness on five channels")
