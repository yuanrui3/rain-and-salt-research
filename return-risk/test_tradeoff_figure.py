"""Read the exported SVG independently of its generator and verify all 25 bars."""
from decimal import Decimal as D
from pathlib import Path
from xml.etree import ElementTree as ET
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT/'return-risk/Results.md').read_text()
PACKED = (ROOT/'ordered-save/Results.md').read_text()
FIG = Path(__file__).with_name('tradeoff.svg').read_text()
NS = '{http://www.w3.org/2000/svg}'


def check(svg):
    doc = ET.fromstring(svg)
    assert doc.attrib['viewBox']=='0 0 1220 570'
    assert all(el.tag in {NS+x for x in ('svg','g','title','desc','text','rect')} for el in doc.iter())
    text = list(doc.iter(NS+'text'))
    labels = [v.text for v in text]
    assert all(s in labels for s in ['NORMAL CHORD  ×  10⁶','ROUGHNESS  ×  10⁶','Shared bytes'])
    marks = [r for r in doc.iter(NS+'rect') if r.get('height')=='12']
    assert len(marks)==50
    shared = re.findall(r'^\| (?:Midpoint|Bit [148]) \| [\d,]+ \| ([\d,]+) \|',SOURCE,re.M)
    shared += re.findall(r'^\| Interleaved \| ([\d,]+) \|',PACKED,re.M)
    pooled = re.findall(r'^\| All \| (Midpoint|Bit [148]|One heat) \| ([.\d]+) \| ([.\d]+) \|',SOURCE,re.M)
    assert len(shared)==5 and len(pooled)==10
    for i,(kind,name) in enumerate(zip(('Midpoint','Bit 1','Bit 4','Bit 8','One heat'),
                                        ('Equal blend','1-bit weights','4-bit weights','8-bit weights','Single heat'),strict=True)):
        n,pk,rms = pooled[i]
        r,pk2,rms2 = pooled[i+5]
        assert n==r==kind
        raw = [D(shared[i].replace(',',''))]+[D(x)*10**6 for x in (rms,pk,rms2,pk2)]
        displayed = [shared[i]]+[format(x,'.3f' if j%2==0 else '.2f') for j,x in enumerate(raw[1:])]
        row = [t for t in text if t.text==name]
        assert len(row)==1
        j = text.index(row[0])
        assert labels[j+1:j+6]==displayed
        for k,scale in enumerate((260000,8,550,50,2200)):
            bg,ink = marks[10*i+2*k:10*i+2*k+2]
            assert bg.get('x')==ink.get('x') and bg.get('y')==ink.get('y')
            assert int(bg.get('y'))+13==int(row[0].get('y'))
            assert abs(D(ink.get('width'))-D(bg.get('width'))*raw[k]/scale)<=D('.0005')
            assert D(ink.get('width'))<=D(bg.get('width'))
            assert int(bg.get('x'))+int(bg.get('width'))<int(text[j+k+1].get('x'))<1220


check(FIG)
for old,new in [('138,763','245,780'),('6.752','6.748'),('Single heat','Equal blend'),
                ('NORMAL CHORD','ROUGHNESS'),('height="12"','height="11"'),
                ('width="174"','width="170"')]:
    assert old in FIG
    try:
        check(FIG.replace(old,new,1))
    except AssertionError:
        continue
    raise AssertionError('Altered visual accepted')
print('PASS 25 values, 25 lengths, paired baselines and six damaged figures')
