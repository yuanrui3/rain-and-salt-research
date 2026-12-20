"""Check every plotted segment against the two RMS values for each fit."""
from collections import Counter
from math import isclose
from pathlib import Path
import re
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent


def verify(svg, rows):
    root = ET.fromstring(svg)
    lines = {}
    for node in root.iter():
        if node.tag.endswith('path') and 'L' in node.attrib['d']:
            x, y, z, w = map(float, re.fullmatch(
                r'M(\d+) (\d+\.\d{3})L(\d+) (\d+\.\d{3})', node.attrib['d']).groups())
            assert z == x+146
            lines.setdefault(x, []).append((node.attrib['stroke'],y,w))
    labels = Counter(node.text for node in root.iter() if node.tag.endswith('text'))
    assert sorted(lines) == [89,360,631,902]
    assert labels['1 reversal'] == 2 and labels['36 reversals'] == labels['27 reversals'] == 1
    for x, channel, cap in zip(sorted(lines), ('byte_rough','byte_normal',
                                                 'continuous_rough','continuous_normal'),
                               (240,32,30,5), strict=True):
        expected = []
        seen = set()
        for r in rows:
            if r[2] != channel:
                continue
            seen.add(int(r[0]))
            a,b = [float(r[i+1])-float(r[i]) for i in (6,9)]
            assert abs(a) > 1e-9 and abs(b) > 1e-9
            color = '#b14b1c' if a*b < 0 else '#166963' if b > 0 else '#264670'
            expected.append((color,349-a*137e6/cap,349-b*137e6/cap))
        assert seen == set(range(164)) and len(expected) == len(lines[x]) == 164
        # Retain the within-colour order of storm IDs, including coincident lines.
        for measured, target in zip(sorted(lines[x], key=lambda t:t[0]),
                                    sorted(expected, key=lambda t:t[0]), strict=True):
            assert measured[0] == target[0]
            assert all(isclose(v,w,rel_tol=0,abs_tol=.00050001)
                       for v,w in zip(measured[1:],target[1:],strict=True))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    chart = (HERE/'deletion.svg').read_text(encoding='utf8')
    records = [s.split() for s in (HERE/'scores.txt').read_text(encoding='ascii').splitlines()[1:]]
    verify(chart, records)
    for bad in (chart.replace('36 reversals','35 reversals'),
                chart.replace('#b14b1c','#166963'), chart.replace('L235 ', 'L236 ', 1)):
        try:
            verify(bad, records)
        except AssertionError:
            continue
        raise AssertionError('bad figure accepted')
    print('PASS 656 line segments, signs, labels and three chart faults')
