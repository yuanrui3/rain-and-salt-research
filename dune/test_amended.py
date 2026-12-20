"""Compare amended and original reports on invented coordinates."""
from io import BytesIO
from amended import load, read_profiles, report
from empty import EXPECTED
import profiles

DATA = b'0 0\n1 1\n2 0\n'
members = {name: DATA for name in EXPECTED}
members['T07_Final_1.txt'] = b'0 1\n1 2\n2 1\n'
for phase in ('Initial', 'Final'):
    members[f'T05_{phase}_3.txt'] = b''
groups = read_profiles(members.__getitem__)
assert [len(x or []) for x in groups[5]] == [3, 3, 0, 3, 3, 0]
assert len(groups) == 28 and 26 not in groups
assert sum(x is not None for g in groups.values() for x in g) == 166
text = report(groups)
rows = text.splitlines()
assert len(rows) == 112
assert [r for r in rows if 'T05' in r] == ['count T05 missing_line3 3,3,0,3,3,0 unavailable']
assert [r for r in rows if 'T26' in r] == ['count T26 missing']
assert sum(' unflagged ' in r for r in rows) == 21
assert sum(' partial ' in r for r in rows) == 6
assert sum(r.startswith('score T') for r in rows) == 81

# Build an independent complete fixture for the original strict implementation.
complete = {j: [profiles.parse(members[f'T{j:02}_{phase}_{i}.txt'] or DATA)
                for phase in ('Initial', 'Final') for i in (1, 2, 3)]
            for j in range(1, 30) if j != 26}
original = profiles.report(complete).splitlines()
assert [r for r in rows if 'T05' not in r] == [r for r in original if 'T05' not in r]

for name in sorted(EXPECTED):
    if not name.startswith(('T05_', 'T29_')):
        continue
    bad = (DATA,) if not members[name] else (b'', b'0 nan\n', b'0 1 2\n')
    for value in bad:
        try:
            read_profiles({**members, name: value}.__getitem__)
        except ValueError as error:
            assert name in str(error)
        else:
            raise AssertionError(f'unexpected substitution accepted for {name}')

try:
    load(BytesIO(b'invented'))
except ValueError as error:
    assert 'Unexpected v1 package' in str(error)
else:
    raise AssertionError('accepted unpinned source')
print('PASS T05 and T26 withheld, 81 unchanged synthetic scores, strict surviving records')
