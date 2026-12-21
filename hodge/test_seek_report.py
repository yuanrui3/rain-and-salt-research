"""Independent one-shot DEFLATE audit of every published cost."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import zlib

from seek_report import results


def audit():
    here = Path(__file__).resolve().parent
    rows = {}
    for line in (here/'strip.txt').read_text().splitlines()[1:]:
        fields = line.split()
        group = (fields[3], fields[1], fields[2])
        key = group + (['2', '3', '7', '8', '10', '12', '13', '14', '16'].index(fields[0]),)
        assert key not in rows
        rows[key] = (fields[4], int(fields[13]))
    assert len(rows) == 162
    original = {}
    payload = {}
    fallback = []
    header, *lines = (here/'seek_streams.txt').read_text().splitlines()
    assert header == 'zlib 1.2.12 1.2.12' and len(lines) == 234
    for line in lines:
        family, material, assignment, length, block, raw = line.split()
        n = int(length)
        assert n in (1, 3, 9)
        data = zlib.decompress(bytes.fromhex(raw), -15)
        assert len(data) == 214*n
        size = min(len(data), len(raw)//2)
        if size == len(data):
            fallback.append((family, n))
        for j in range(n):
            key = (family, material, assignment, n*int(block)+j)
            assert key in rows and (key, n) not in payload
            chunk = data[214*j:214*(j+1)]
            assert original.setdefault(key, chunk) == chunk
            payload[key, n] = size
    assert fallback == [('Split', 1)]*6
    assert len(payload) == 486
    costs = defaultdict(list)
    pairs = defaultdict(list)
    for key, (change, size) in rows.items():
        family = key[0]
        pairs[family, change].append((size+4, payload[key, 1]+4))
        costs[family, 'Fixed'].append((214, 214))
        costs[family, 'Four'].append((size+4, size))
        for n in (1, 3, 9):
            fetched = payload[key, n]
            costs[family, 'D'+str(n)].append((Fraction(fetched+4, n), fetched))
    return pairs, costs


def main():
    here = Path(__file__).resolve().parent
    report = (here/'SeekResults.md').read_text()
    pairs, costs = audit()
    primary, archive = results()
    assert len(primary) == len(pairs) == 6 and len(archive) == len(costs) == 15
    for f, change, count, a, b, diff, wins, ties, losses in primary:
        records = pairs.pop((f, change))
        deltas = [x-y for x, y in records]
        assert count == len(records) and a == sum(x for x, _ in records)
        assert a-b == diff == sum(deltas)
        assert wins == sum(d < 0 for d in deltas) and ties == deltas.count(0)
        assert count-wins-ties == losses
        assert f'| {f} | {change} | {count} | {a} | {b} | {diff} | {wins} | {ties} | {losses} |' in report
    for f, label, stored, mean, peak in archive:
        items = costs.pop((f, label))
        assert len(items) == 54 and stored == sum(x for x, _ in items)
        assert peak == max(y for _, y in items) and mean*54 == sum(y for _, y in items)
        assert f'| {f} | {label} | {stored} | {float(mean):.2f} | {peak} |' in report
    assert not costs and not pairs
    assert f'{1-primary[0][3]/primary[0][4]:.1%}' == '18.3%'
    size = {label: s for f, label, s, _, _ in archive if f == 'Direct'}
    assert size['D3']-size['Four'] == -47
    assert size['D3']-18*4-(size['Four']-54*4) == 97
    assert size['D3']-18*2-(size['Four']-54*2) == 25
    assert size['D9']-6*2 < size['Four']-54*2
    assert '18.3%' in report and '25 bytes more' in report
    print('PASS all 234 stored candidates, 486 lookups, 21 table rows and index sensitivity')


if __name__ == '__main__':
    main()
