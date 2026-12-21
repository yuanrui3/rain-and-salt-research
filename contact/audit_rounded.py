"""Check the printed record without calling the two study implementations."""
from pathlib import Path


def rounded(x, q):
    return min((q*k for k in range(x//q-1, x//q+3)), key=lambda y:(abs(y-x), -y))


def parse(values):
    pairs = tuple(tuple(map(int, cell.split(','))) for cell in values)
    assert all(len(p) == 2 for p in pairs)
    assert all(a == b for a, b in pairs[:2])
    return pairs


def encode(history, q):
    return tuple((rounded(h, q), rounded(m, q)) for h, m in history)


def decision(indices, end):
    if not indices:
        return 'never'
    last = max(indices)
    if last+3 > end:
        return f'censored/{end}'
    return f'bracket/{last}/{last+1}/{end-last-1}'


def status(history):
    return decision([t for t, (a, b) in enumerate(history) if abs(a-b) >= 11], len(history)-1)


def reference(data, q):
    # Both preimages have the same offsets. The difference can change by
    # any integer from -(q-1) to q-1. Propagate a set of last-hit times.
    last = {-1}
    for t, (a, b) in enumerate(data[2:], 2):
        reachable = {abs(a-b+d) >= 11 for d in range(1-q, q)}
        new = {t} if True in reachable else set()
        if False in reachable:
            new |= last
        last = new
    return {decision([] if t == -1 else [t], len(data)-1) for t in last}


def validate(text):
    lines = iter(text.splitlines())
    first = next(lines).split()
    assert first[0] == 'raw'
    raw = parse(first[1:])
    assert len(raw) == 13
    cases = {}
    for q in (1, 2, 4, 8, 16):
        r = next(lines).split()
        assert r[:2] == ['readings', str(q)]
        levels = parse(r[2:])
        assert encode(raw, q) == levels
        for end in range(4, 13):
            s = next(lines).split()
            assert s[:3] == ['case', str(q), str(end)]
            data = levels[:end+1]
            exact, direct = status(raw[:end+1]), status(data)
            assert s[3:5] == [exact, direct]
            answers = reference(data, q)
            assert len(s[5:]) == len(answers) and set(s[5:]) == answers
            if len(answers) > 1:
                for outcome in s[5:]:
                    example = next(lines).split()
                    assert example[:4] == ['witness', str(q), str(end), outcome]
                    history = parse(example[4:])
                    assert encode(history, q) == data and status(history) == outcome
            cases[q, end] = exact, direct, answers
    assert next(lines) == 'primary_unique '+str(len(cases[4, 12][2]) == 1)
    assert next(lines, None) is None
    return cases


if __name__ == '__main__':
    cases = validate(Path(__file__).with_name('rounded.txt').read_text())
    print('PASS', len(cases), 'outcome sets, original and rounded decisions, and all witnesses')
