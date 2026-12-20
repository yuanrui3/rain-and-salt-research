"""Check the displayed intervals, conditional rankings and plot labels."""
from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent


def verify(text, chart, report):
    records = {tuple(row.split()[:5]): row.split()[5:] for row in report.splitlines()[1:]}
    assert len(records) == 90
    rows = ['| Comparison | Shared shift | Separate shifts |', '|---|---:|---:|']
    pairs = [('neural','omitted'), ('table','omitted'), ('neural','table')]
    names = {'neural':'neural', 'table':'table', 'omitted':'omission'}
    for a,b in pairs:
        cols = [names[a].capitalize()+' minus '+names[b]]
        for mode in ('common', 'separate'):
            record = records['8','normal',a,b,mode]
            lo,hi = (D(x)*10**6 for x in record[4:6])
            l = lo.quantize(D('.01'), rounding=ROUND_FLOOR)
            h = hi.quantize(D('.01'), rounding=ROUND_CEILING)
            cols.append(f'[{l}, {h}]'.replace('-', '−'))
        rows.append('| '+' | '.join(cols)+' |')
    assert [r for r in text.splitlines() if r.startswith('|')] == rows
    labels = {int(x.attrib['x']): [] for x in ET.fromstring(chart) if x.tag.endswith('text')
              and x.attrib['x'] in ('804','912','1010')}
    assert len(labels) == 3
    for x in ET.fromstring(chart):
        if x.tag.endswith('text') and int(x.attrib['x']) in labels and int(x.attrib['y']) > 150:
            labels[int(x.attrib['x'])].append(x.text)
    for column, mode in zip(sorted(labels), ('common','separate','local')):
        expected = []
        for channel in ('rough','normal'):
            for a,b in pairs:
                record = records['8',channel,a,b,mode]
                assert record[3] == ('second' if b == 'table' else 'first')
                if mode != 'local':
                    reversal = b == 'table' or (mode == 'separate' and channel == 'normal')
                    assert record[6] == ('both_signs' if reversal else 'first')
                    at12 = records['12',channel,a,b,mode]
                    assert at12 == records['12',channel,a,b,'common']
                    assert at12[6] == ('both_signs' if b == 'table' else 'first')
                limit = record[0]
                label = '>10' if limit == 'through_one' else f'{D(limit.split(":")[1])*10/1048576:.3f}'
                if mode == 'common' and b == 'table':
                    assert label+' mm' in text
                expected.append(label)
        assert labels[column] == expected
    for key, record in records.items():
        if key[0] in ('2','14','16'):
            assert record[0] == record[3] == record[6] == record[9] == 'tie'


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    verify(*[(ROOT/name).read_text(encoding='utf8') for name in
             ('Results.md','limits.svg','results.txt')])
    print('PASS paired table, 18 chart entries and comparison decisions')
