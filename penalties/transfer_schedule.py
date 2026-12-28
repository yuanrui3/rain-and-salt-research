"""Shared visit schedules for detecting a split in an old material identity."""
from collections import Counter
from pathlib import Path

MINUTES = range(1, 185)
BUDGET = (1, 4, 8, 16, 33)
MODES = ('reference', 'neural')


def cases():
    lines = Path(__file__).with_name('transfer-support.txt').read_text().splitlines()
    rows = []
    for line in lines:
        s = line.split()
        if s[0] == 'peak':
            continue
        mode, family, _, _, minute, lamps, valid, _, _, *errors = s
        assert mode in MODES and 0 <= int(family) < 26 and int(minute) in MINUTES
        assert lamps == '33' and valid == '1' and errors == ['0']*3
        rows.append((mode, int(family)//2, int(minute)))
    assert Counter(m for m, _, _ in rows) == dict(reference=23, neural=11)
    return rows


def schedules(train, k):
    freq = Counter(t for _, _, t in train)
    order = sorted(MINUTES, key=lambda t: (-freq[t], t))
    start = max(range(1, 186-k), key=lambda s: sum(freq[t] for t in range(s, s+k)))
    return {'repeat': [order[0]]*k, 'window': list(range(start, start+k)),
            'free': sorted(order[:k])}


def run():
    data = cases()
    observed = {t for _, _, t in data}
    print('minimum window free', max(observed)-min(observed)+1, len(observed))
    for k in BUDGET:
        total = Counter()
        for fold in range(-1, 13):
            train = [r for r in data if r[1] != fold]
            test = [r for r in data if fold == -1 or r[1] == fold]
            for policy, times in schedules(train, k).items():
                hits = Counter(m for m, _, t in test if t in times)
                print(k, fold, policy, len(test), *(hits[m] for m in MODES), ','.join(map(str, times)))
                if fold != -1:
                    for m in MODES:
                        total[policy, m] += hits[m]
        for policy in ('repeat', 'window', 'free'):
            print(k, 'pooled', policy, len(data), *(total[policy, m] for m in MODES))


if __name__ == '__main__':
    run()
