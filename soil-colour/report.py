"""Offline exact reconstruction from products, counts and four cycle witnesses."""
from fractions import Fraction as Q
from math import prod
from pathlib import Path

NAMES = ('constant', 'integer', 'reported', 'joint')
BANDS = {470,550,650}


def parse(text, n):
    rows = text.splitlines()
    assert rows[:3] == ['grouping count singleton_groups',
                        'repeat size max_pair_product max_triangle_product',
                        'edge from_nm to_nm source_index ratio']
    data = []
    for line in rows[3:]:
        name, *cells = line.split()
        if name in NAMES:
            assert name == NAMES[len(data)] and len(cells) == 2
            count, single = map(int, cells)
            assert 0 <= single <= count <= n
            data.append((name, count, single, [], []))
        elif name == 'repeat':
            total, pair, triangle = cells
            p,t = Q(pair), Q(triangle)
            assert int(total) > 1 and p >= 1 and t >= 1
            assert not data[-1][-1]
            data[-1][3].append((int(total),p,t))
        else:
            assert name == 'edge'
            j,k,source,ratio = cells
            assert int(j) in BANDS and int(k) in BANDS and j != k and Q(ratio) > 0
            data[-1][4].append((int(j),int(k),Q(source),Q(ratio)))
    assert len(data) == 4 and data[0][1] == 1
    for _, count, single, groups, cycle in data:
        assert len(groups)+single == count and single+sum(r[0] for r in groups) == n
        assert 2 <= len(cycle) <= 3 and len(set(e[0] for e in cycle)) == len(cycle)
        assert [r[0] for r in cycle] == [r[1] for r in cycle[-1:]+cycle[:-1]]
        sixth = prod(r[-1] for r in cycle)**(6//len(cycle))
        assert sixth == max([Q(1)]+[max(p**3,t**2) for _,p,t in groups])
    return data


def violates(product, length, value, scale):
    return (product.numerator*(scale-value)**length >
            product.denominator*(scale+value)**length)


def summary(text, n=679):
    data = parse(text, n)
    lines = ['state groups repeated records_in_repeats largest last_fail_ppm first_fit_ppm',
             'tolerance_percent incompatible_groups their_records triangle_only_groups their_records']
    previous = n
    prior_fit = 10**6
    for name, count, single, groups, cycle in data:
        # Check the minimum by using only the supplied attaining cycle.
        worst = prod(r[-1] for r in cycle)
        low, high = -1, 10**6
        while high-low > 1:
            k = (low+high)//2
            if violates(worst,len(cycle),k,10**6):
                low = k
            else:
                high = k
        largest = max([1]+[r[0] for r in groups])
        assert largest <= previous and high <= prior_fit
        previous, prior_fit = largest, high
        def status(k,scale):
            failures = []
            triangles = []
            for size,p,t in groups:
                if violates(p,2,k,scale):
                    failures.append(size)
                elif violates(t,3,k,scale):
                    triangles.append(size)
                    failures.append(size)
            return len(failures),sum(failures),len(triangles),sum(triangles)
        assert status(high,10**6)[0] == 0
        assert low < 0 or status(low,10**6)[0] > 0
        left = 'none' if low < 0 else str(low)
        lines.append(f'{name} {count} {len(groups)} {n-single} {largest} {left} {high}')
        for percentage in (1,5,10):
            lines.append(' '.join(map(str, (percentage,*status(percentage,100)))))
        if name == 'reported':
            result = 'uninformative' if not groups else (
                'incompatible' if status(5,100)[0] else 'fits')
            lines.append('primary '+result)
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(summary(Path(__file__).with_name('products.txt').read_text(encoding='ascii')), end='')
