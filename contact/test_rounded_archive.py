"""Exercise the output checker on an invented signed series before fixture replay."""
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch
from audit_rounded import validate
import rounded


def invented(end):
    effects = (0, 0, 29, -12, 4, 11, 0, -19, -8, 0, 0, 0, 0)
    return tuple((v-t, -t) for t, v in enumerate(effects[:end+1]))


def reject(lines):
    try:
        validate('\n'.join(lines))
    except (AssertionError, StopIteration, ValueError):
        return
    raise AssertionError('accepted an altered archive')


def test():
    stream = StringIO()
    with patch.object(rounded, 'series', invented), redirect_stdout(stream):
        rounded.run()
    archive = stream.getvalue()
    cases = validate(archive)
    assert len(cases) == 45
    original = archive.splitlines()
    witness = next(i for i, s in enumerate(original) if s.startswith('witness '))
    case = witness-1
    assert original[case].startswith('case ')
    reject(original[:witness]+original[witness+1:])
    reject(original+['unexpected'])
    for i, j, bad in ((1, 2, '1,1'), (case, 4, 'wrong'),
                      (case, 5, 'never/99'), (witness, 4, '0,1'),
                      (witness, -1, '2000,2000'), (-1, 1, 'unknown')):
        lines = original.copy()
        fields = lines[i].split()
        fields[j] = bad
        lines[i] = ' '.join(fields)
        reject(lines)
    print('PASS invented archive and eight malformed records')


if __name__ == '__main__':
    test()
