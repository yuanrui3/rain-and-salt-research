from xml.etree import ElementTree as ET
from cadence_figure import render,extract

rows = []
for m in (1,2,3,6):
    for name,n in [('Raw',90000),('Canonical',40000)]:
        rows.append(f'| {name} | {10*m} | {m} | {n} | 0 | {n} | 0 | {m if n<45247 else 0} |')
text = '\n'.join(rows)
root = ET.fromstring(render(extract(text)))
bars = [float(r.attrib['width']) for r in root.findall('.//{*}rect')][3:]
assert bars==[540.,240.]*4
for bad in (text+'\n'+rows[0],text.replace('90000','30000')):
    try:
        extract(bad)
    except AssertionError:
        continue
    raise AssertionError('Corrupt chart input accepted')
print('Chart widths, duplicate and budget checks passed')
