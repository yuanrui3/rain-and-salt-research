"""Recover the original codes and validate the previous indexed comparison."""
from collections import defaultdict
from strip_score import measure
from strip_table import FAMILIES, read


def sequences():
    from trace import inputs, slopes, assign, ec
    records = defaultdict(list)
    rows = iter(read())
    primary = 0
    for time, material, normals in inputs():
        for incoming in (False, True):
            assignment = 'in' if incoming else 'out'
            e = assign(slopes(normals[1])-slopes(normals[0]), incoming)
            for family in FAMILIES:
                row = next(rows)
                key = family, material, assignment
                assert str(time) == row['time']
                assert key == (row['family'], row['material'], row['assignment'])
                original = ec.encode(family, e)
                values = measure(family, original)
                assert list(map(str, values)) == list(row.values())[5:16]
                if family == 'Direct' and row['change'] == 'nonzero':
                    primary += int(row['indexed'])
                records[key].append((original, row))
    assert primary == 3566 and next(rows, None) is None
    assert len(records) == 18 and all(len(v) == 9 for v in records.values())
    return records
