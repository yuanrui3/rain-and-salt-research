"""Optional source link. Regenerate the local count summary, retaining no raw rows."""
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as Q
from itertools import combinations, groupby
from math import factorial, prod
from pathlib import Path
import sys

from ledger import TITLE, scores, unpack
from matching import compare, counts, endpoints, spread

ORIGINAL = Path(__file__).resolve().parents[1]/'soil-colour'
sys.path.insert(0, str(ORIGINAL))
from aggregate import derive
from extract import extract, numeric
from report import parse
from shape import Group
from verify_source import audit

FIVE = Q(21,19)**2


def enumerate_local(n, costs, accept):
    good = [ab for ab,v in zip(combinations(range(n), 2), costs, strict=True) if accept(v)]
    return len(good), sum(not set(a).intersection(b) for a,b in combinations(good, 2))


def certificate(groups, bound):
    if not 1 <= bound <= FIVE:
        raise ValueError('unexpected tolerance ordering')
    summary = Counter()
    sizes = {}
    for n,k,values in groups:
        sizes[n] = tuple(factorial(n)//(factorial(n-2*j)*2**j*factorial(j))
                         for j in range(n//2+1))
        assert (1,*enumerate_local(n, values, lambda v: True))[:len(sizes[n])] == sizes[n]
        lt = enumerate_local(n, values, lambda v: v < bound)
        le = enumerate_local(n, values, lambda v: v <= bound)
        fit = enumerate_local(n, values, lambda v: v <= FIVE)
        summary[n,k,*lt,*le,*fit] += 1
    lines = [TITLE]
    for key, copies in sorted(summary.items()):
        lines.append(' '.join(map(str,(copies,*key))))
    text = '\n'.join(lines)+'\n'
    independent = scores(unpack(text))
    rank = compare(groups, bound)
    original = counts(groups, lambda v: v <= FIVE)
    for expected, split, fit in zip(independent, rank, original, strict=True):
        assert expected == (*split, fit, sum(split))
    assert independent[1][4] == prod(sizes[n][k] for n,k,x in groups)
    return text


def support(rows):
    # Count repeated labels via adjacent equal records in sorted order.
    # This preserves the parent size of each repeat as well as the total.
    pairs = sorted((Decimal(row[1]), Decimal(row[2])) for row in rows)
    counts = Counter()
    for _, block in groupby(pairs, key=lambda item: item[0]):
        sequence = [temp for water,temp in block]
        n = len(sequence)
        if n > 1:
            adjacent = sum(a == b for a,b in zip(sequence,sequence[1:]))
            counts[n,adjacent] += 1
    return counts


def reduce_rows(rows, expected):
    parents = defaultdict(list)
    for record in rows:
        _, moisture, temperature, *bands = map(numeric, record)
        parents[moisture].append((temperature, bands))
    assert Counter(map(len, parents.values())) == {1:379,2:93,3:24,4:8,5:2}
    used, groups = [], []
    for block in parents.values():
        n = len(block)
        if n == 1:
            continue
        labels = Counter(t for t,x in block)
        if max(labels.values()) > 2:
            raise ValueError('unexpected larger repeat')
        k = sum(count == 2 for count in labels.values())
        values = []
        for i,j in endpoints(n):
            a,x = block[i]
            b,y = block[j]
            value = spread(x,y)
            assert value == max(Group((x,y)).products[:3])
            values.append(value)
            if a == b:
                used.append(value)
        groups.append((n,k,values))
    assert sum(len(x) for n,k,x in groups) == 233
    assert len(used) == sum(k for n,k,x in groups) == 5
    assert sorted(used) == sorted(expected)
    text = certificate(groups, max(used))
    assert Counter((n,k) for n,k,_ in unpack(text)) == support(rows)
    return text


def from_source(data):
    text = (ORIGINAL/'products.txt').read_text(encoding='ascii')
    rows = extract(data)
    assert derive(rows) == text
    audit(data, text)
    label, num, unique, blocks, edges = parse(text, 679)[-1]
    assert (label,num,unique) == ('joint',674,669) and all(n==2 for n,p,t in blocks)
    return reduce_rows(rows, [p for n,p,t in blocks])


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(from_source(sys.stdin.buffer.read(1696783)), end='')
