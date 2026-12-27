"""What the reported sampling phase forces, conditional on the printed totals."""
FIRST, LAST, COUNT, CLEAR, STOP = 554, 1499, 843, 1507, 4000
STEPS = (1, 8, 9, 10, 16, 17, 33, 50)


def forced(first, last, number, start, period):
    if not first < start < last or period <= 0:
        raise ValueError('Invalid sampled gap')
    holes = set(range(start, last+1, period))
    slack = last-first+1-number-len(holes)
    if slack < 0 or last in holes:
        raise ValueError('Inconsistent phase and totals')
    if slack:
        raise ValueError('Underdetermined loading')
    return holes


def phase(k, p, holes):
    # First and last eligible loaded ticks on this clock.
    left = FIRST+(p-FIRST)%k
    right = LAST-(LAST-p)%k
    while left in holes:
        left += k
    while right in holes:
        right -= k
    if left > right:
        return None, None, None, False
    inside = [t for t in holes if left < t < right and t%k == p]
    unloaded = min(inside, default=right+k)
    clear = CLEAR+(p-CLEAR)%k
    return (unloaded if unloaded < STOP else None, clear if clear < STOP else None,
            clear if clear+2*k < STOP else None, bool(inside))


def summary(k, holes):
    phases = [phase(k, p, holes) for p in range(k)]
    early, clean, suffix, interruptions = zip(*phases)
    assert sorted(clean) == list(range(CLEAR, CLEAR+k)) and clean == suffix
    times = [v-CLEAR for v in early if v >= CLEAR]
    return (k, sum(interruptions), sum(t <= LAST for t in early),
            sum(LAST < t < CLEAR for t in early), early.count(CLEAR),
            sum(t > CLEAR for t in early), max(times, default='—'))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    holes = forced(FIRST, LAST, COUNT, 574, 9)
    for k in STEPS:
        print(*summary(k, holes))
