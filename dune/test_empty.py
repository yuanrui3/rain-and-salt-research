"""Check the narrow T05 source amendment using invented file sizes."""
from empty import audit

rows = [(f'T{j:02}_{phase}_{line}.txt', 0 if j==5 and line==3 else 1)
        for j in range(1,30) if j!=26 for phase in ('Initial','Final') for line in (1,2,3)]
assert audit(rows) == (168,166,1,1)
for i, (name, size) in enumerate(rows):
    for invalid in (rows[:i]+rows[i+1:], rows+[rows[i]],
                    rows[:i]+[(name, int(not size))]+rows[i+1:]):
        try:
            audit(invalid)
        except ValueError:
            continue
        raise AssertionError('changed exception accepted')
print('PASS two required empty names and 504 rejected inventory changes')
