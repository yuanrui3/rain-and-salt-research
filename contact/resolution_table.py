"""Summarize all outcomes and distinguish matching from identification."""
from pathlib import Path
from audit_rounded import validate


def short(label):
    fields = label.split('/')
    if fields[0] == 'bracket':
        return fields[1]
    return {'never':'N', 'censored':'C'}[fields[0]]


def table(cases):
    lines = ['| Last second | Original | 1 µm | 2 µm | 4 µm | 8 µm | 16 µm |',
             '|---:|---|---|---|---|---|---|']
    for end in range(4, 13):
        answers = [cases[q, end] for q in (1, 2, 4, 8, 16)]
        exact, = {record[0] for record in answers}
        row = [str(end), short(exact)]
        for raw, direct, options in answers:
            assert {raw, direct} <= options
            values = [short(item) for item in options]
            assert len(values) == len(set(values))
            ordered = sorted(values, key=lambda v: -1 if v == 'N' else end if v == 'C' else int(v))
            row.append(', '.join(ordered))
        lines.append('| '+' | '.join(row)+' |')
    return '\n'.join(lines)


def summary(cases):
    counts = {}
    for q in (1, 2, 4, 8, 16):
        values = [cases[q, end] for end in range(4, 13)]
        counts[q] = (sum(len(opts) == 1 for a, b, opts in values),
                     sum(a == b and len(opts) > 1 for a, b, opts in values),
                     sum(a != b for a, b, opts in values))
        assert sum(counts[q]) == 9
    return counts


if __name__ == '__main__':
    data = validate(Path(__file__).with_name('rounded.txt').read_text())
    print(table(data))
    print('q unique matching_ambiguous changed')
    for q, row in summary(data).items():
        print(q, *row)
