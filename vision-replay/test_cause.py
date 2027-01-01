"""Independent integer forward filter for the rational path enumeration."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cause import experiment


def forward(sticky, end, cleared):
    # States 0..3 encode obstruction in bit 1 and nuisance in bit 0.
    table = {(s, 0): w for s, w in enumerate((9, 3, 3, 1))}
    for t in range(-3, 4 if cleared else 1):
        new = Counter()
        for (old, word), mass in table.items():
            for s in range(4):
                if cleared and t >= -1 and s >> 1 != int(t == -1):
                    continue
                w = mass
                for bit in (1, 2):
                    positive = (9 if old & bit else 1) if bit == sticky else 3
                    w *= positive if s & bit else 12 - positive
                updated = (2 * word + bool(s)) % 16 if t <= end else word
                new[s, updated] += w
        table = new
    law = Counter()
    for (s, word), w in table.items():
        law[word, s >> 1] += w
    return law


def fit(law, word, count=False):
    total = positive = 0
    for (other, x), n in law.items():
        if other == word or (count and word % 2 == other % 2
                             and word.bit_count() == other.bit_count()):
            total += n
            positive += x * n
    return Q(positive, total)


def check():
    if not __debug__:
        raise RuntimeError('verification requires assertions')
    base = forward(2, 0, False)
    # Post-analysis interpretation of the threshold in the frozen study.
    assert all((fit(base, i) >= Q(1, 2)) == (i % 4 == 3) for i in range(16))
    expected = {}
    for name, bit in zip('ABC', (2, 1, 0)):
        law = forward(bit, 0, False)
        n = 16 * 144**4
        assert sum(law.values()) == n
        clear = [forward(bit, j, True) for j in range(4)]
        # First move 1 -> 0, then remain at 0 through three more transitions.
        event = Q(1, 4) * (Q(1, 4) * Q(11, 12)**3 if bit == 2 else Q(3, 4)**4)
        d = int(event * 16 * 144**7)
        assert all(sum(c.values()) == d for c in clear)
        rows = {}
        for rule, fn in {
            'current': lambda i: Q(4 * (i & 1), 7),
            'previous': lambda i: Q(4 * ((i >> 1) & 1), 7),
            'count_A': lambda i: fit(base, i, True),
            'ordered_A': lambda i: fit(base, i),
            'reverse_A': lambda i: fit(base, (i & 5) | ((i & 8) >> 2) | ((i & 2) << 2)),
            'oracle': lambda i: fit(law, i),
        }.items():
            p = list(map(fn, range(16)))
            alarm = {i for i, v in enumerate(p) if v >= Q(1, 2)}
            loss = sum(law[i, 1]*(1-p[i])**2 + law[i, 0]*p[i]**2 for i in range(16))/n
            miss = 1 - Q(4 * sum(law[i, 1] for i in alarm), n)
            false = Q(4 * sum(law[i, 0] for i in alarm), 3*n)
            post = [Q(sum(c[i, 0] for i in alarm), d) for c in clear]
            rows[rule] = (loss, miss, false, *post, sum(post)/4)
        expected[name] = event, rows
    assert expected == experiment()
    print('PASS 3 event masses and 144 exact scores from integer forward filter')
    for name, (mass, rows) in expected.items():
        print(name, 'event', mass, 'Brier miss false_alarm clear0 clear1 clear2 clear3 clear_mean')
        for rule, scores in rows.items():
            print(rule, *scores)


if __name__ == '__main__':
    check()
