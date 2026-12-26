"""Recheck the one-step decision without refining edge classes."""
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP, localcontext
import sys


def one_step(table):
    n = len(table)-1
    edges = [tuple(table[min(n,max(0,i+1+d))]-table[min(n,max(0,i+d))]
                   for d in (-1,0,1)) for i in range(n)]
    # Store each observed block once. Ends must differ from a collapsed edge.
    words = set()
    labels = 1
    for i in range(n):
        if not any(edges[i]):
            continue
        for j in range(i,n):
            if any(edges[j]):
                block = tuple(edges[i:j+1])
                if block not in words:
                    labels += n-(j-i)
                    words.add(block)
    return labels


def summary(results):
    def triple(seq):
        a = sorted(seq)
        assert len(a)==16
        return f'{a[0]} / {(a[7]+a[8])/2:.1f} / {a[-1]}'
    first,last = zip(*results)
    return [str(sum(i<2 for i in first)),triple(first),triple(last)]


def check(rendered,records):
    rows = [[v.strip() for v in line.strip('|').split('|')]
            for line in rendered.splitlines() if line.startswith('| ')][1:]
    assert len(rows)==6
    for mode in ('neural','analytic','base'):
        for bits in (8,12):
            expected = summary(records[mode,bits])
            assert rows.pop(0)==[mode,str(bits),*expected]
    successes = sum(i<2 for i,j in records['neural',8])
    outcome = 'met' if successes>16-successes else 'missed'
    assert f'output {outcome} the strict majority criterion ({successes} of 16).' in rendered


def verify():
    from horizon_score import profile
    root = Path(__file__).resolve().parent
    sys.path.insert(0,str(root.parent/'scope'))
    from material_bound import decode
    records = {}
    with localcontext() as ctx:
        ctx.prec = 1200
        for mode in ('neural','analytic','base'):
            tables = decode(mode)
            for bits in (8,12):
                records[mode,bits] = []
                for row in tables:
                    table = tuple(int((Decimal.from_float(float(x))*((1<<bits)-1))
                                      .to_integral_value(rounding=ROUND_HALF_UP)) for x in row)
                    series = profile(table)
                    assert series[1]==one_step(table)
                    first = sum((n-1).bit_length()<23 for n in series)
                    last = sum(n<5559681 for n in series)
                    records[mode,bits].append((first,last))
    check((root/'HorizonResults.md').read_text(),records)
    print('One-step counts, summaries and decision verified.')


if __name__=='__main__':
    verify()
