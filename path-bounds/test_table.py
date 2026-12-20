"""Independently check every displayed interval and its rounding direction."""
from decimal import Decimal as D
from pathlib import Path
import re

from audit import audit


def require(ok, label):
    if not ok:
        raise ValueError(label)


def validate(text, records):
    lines = [line for line in text.splitlines() if line.startswith('|')]
    require(lines[:2] == ['| Coverage | Pairs | C² | S² | C² + S² | 2CS | D² |',
                          '|---|---|---:|---:|---:|---:|---:|'], 'column labels')
    require(len(lines) == 8, 'row count')
    rows = iter(lines[2:])
    for label, mask in (('Open', 'open'), ('Reference', 'gated')):
        for group, key in (('All 164', 'all'), ('Omit 30', 'omit30'), ('Only 30', 'only30')):
            cells = [s.strip() for s in next(rows).split('|')]
            require(cells[:3] == ['', label, group] and len(cells) == 9 and cells[-1] == '',
                    'row key')
            for cell, term in zip(cells[3:-1], ('C2', 'S2', 'squares', 'cross', 'D2'), strict=True):
                lo, hi = (x*10**9 for x in records[mask, key, 'difference', term])
                if term == 'D2':
                    require(lo == hi and cell == f'{lo:.2f}'.replace('-', '−'), 'total')
                    continue
                match = re.fullmatch(r'\[(−?\d+\.\d{2}), (−?\d+\.\d{2})\]', cell)
                require(match, 'interval syntax')
                a, b = (D(x.replace('−', '-')) for x in match.groups())
                require(0 <= lo-a < D('.01') and 0 <= b-hi < D('.01'), 'outward rounding')


def corruptions(text):
    # Move each displayed value inward and outward by one displayed unit.
    rows = text.splitlines()
    for index, line in enumerate(rows):
        if not line.startswith(('| Open |', '| Reference |')):
            continue
        for match in re.finditer(r'−?\d+\.\d{2}', line):
            x = D(match.group().replace('−', '-'))
            for step in (D('0.01'), D('-0.01')):
                altered = f'{x+step:.2f}'.replace('-', '−')
                changed = line[:match.start()]+altered+line[match.end():]
                yield '\n'.join(rows[:index]+[changed]+rows[index+1:])
    yield text.replace('C² + S²', 'C² − S²')
    yield text.replace('| Reference | All 164 |', '| Open | All 164 |')
    yield text.replace('| Omit 30 |', '| Only 30 |', 1)
    yield text+'\n| Extra |'


def test():
    here = Path(__file__).resolve().parent
    records = audit((here/'results.txt').read_text(encoding='ascii'))
    text = (here/'Results.md').read_text(encoding='utf8')
    validate(text, records)
    count = 0
    for changed in corruptions(text):
        try:
            validate(changed, records)
        except ValueError:
            count += 1
        else:
            raise AssertionError('accepted an altered table')
    require(count == 112, 'mutation count')
    print('PASS 54 displayed values and 112 rejected table alterations')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
