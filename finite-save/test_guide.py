"""Recover the public summary from the generated report, checking precision."""
from pathlib import Path
from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR
import re


def verify(report,guide):
    rows = [[c.strip() for c in row.strip('|').split('|')]
            for row in report.splitlines() if row.startswith('| ')]
    data = {r[0]:r for r in rows if len(r)==7}
    overall = [r[2:] for r in rows if len(r)==4 and r[1]=='All']
    assert len(overall)==13 and len(set(map(tuple,overall)))==1
    assert all(f'**{x}**' in guide for x in overall[0])
    assert [data[label][4] for label in ('Ideal','Heats 48','Edges 48','Both 48')]==['2','2','3','3']
    assert 'from two mismatched observations to three out of 721' in guide
    summary = [[v.strip() for v in s.strip('|').split('|')]
               for s in guide.splitlines() if re.match(r'^\| [0-9]',s)]
    assert [s[0] for s in summary]==['16','24','32','48']
    for p,cost,count,percent in summary:
        record = data['Both '+p]
        assert cost==f'{int(record[1]):,}' and count==record[4]
        l,h = [D(x)*100 for x in record[-1].strip('[]').split(', ')]
        if p=='48':
            unit = D('0.000000000001')
            assert percent==(f'{l.quantize(unit,rounding=ROUND_FLOOR):f}%–'
                             f'{h.quantize(unit,rounding=ROUND_CEILING):f}%')
        else:
            assert percent==f'{l:.4g}%'==f'{h:.4g}%'


root = Path(__file__).resolve().parent
report = (root/'Results.md').read_text()
guide = (root/'README.md').read_text()
verify(report,guide)
for value in ('108,866','0.0007381%','0.000000001885%','0.000524433487','three out of 721'):
    assert value in guide
    try:
        verify(report,guide.replace(value,'0',1))
    except AssertionError:
        continue
    raise AssertionError('Changed summary accepted')
print('PASS rounded percentages, outward bounds, shading peaks and five mutations')
