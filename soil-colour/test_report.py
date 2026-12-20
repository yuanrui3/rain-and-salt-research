"""Independent count, bound and interval-plot checks using derived products."""
from fractions import Fraction as Q
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from report import parse

HERE = Path(__file__).resolve().parent


def verify(products, plot, text):
    common, rounded, exact, joint = parse(products,679)
    # At the global optimum the strongest triangle strictly exceeds every pair.
    assert common[3][0][2]**2 > common[3][0][1]**3
    assert [r[2] for r in common[4]] == [184,414,48]
    _, count, single, groups, cycle = exact
    assert (count,single,len(groups)) == (506,379,127)
    assert sum(n for n,_,_ in groups) == 300
    assert joint[1:3] == (674,669)
    bad = [size for size,p,t in groups if p > Q(21,19)**2 or t > Q(21,19)**3]
    assert (len(bad),sum(bad)) == (2,6)
    by_id = {int(index): value if (i,j) == (470,650) else 1/value
             for i,j,index,value in cycle}
    low,high = by_id[414],by_id[641]
    for d,ok in ((Q(5,100),False),(Q(85308,10**6),False),(Q(85309,10**6),True)):
        assert (low*(1+d)**2 >= high*(1-d)**2) == ok
    for phrase in ('2 of 127 repeated moisture readings', 'six observations',
                   '125 repeated groups', 'records 414 and 641', '8.5308%', '8.5309%',
                   '669 of 679', 'records 184, 414 and 48'):
        assert phrase in text
    root = ET.fromstring(plot)
    bars = [re.fullmatch(r'M([.0-9]+) [0-9]+H([.0-9]+)',e.attrib['d']) for e in root.iter()
            if e.tag.endswith('path') and 'H' in e.attrib['d']]
    dots = [e.attrib['cx'] for e in root.iter() if e.tag.endswith('circle')]
    labels = [e.text for e in root.iter() if e.tag.endswith('text')]
    assert len(bars) == len(dots) == 2
    for (idx,v),bar,dot in zip(((414,low),(641,high)),bars,dots,strict=True):
        assert f'Record {idx}' in labels
        x,y = bar.groups()
        for value,pixel in ((v,dot),(v*Q(19,21),x),(v*Q(21,19),y)):
            assert abs((Q(pixel)-190)/2200+Q(1,4)-value) < Q(1,40000000)
            assert f'{float(value):.3f}' in (text if value==v else labels)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    src = [(HERE/file).read_text(encoding='utf8') for file in
           ('products.txt','intervals.svg','Results.md')]
    verify(*src)
    for field, before, after in ((0,'641 ','642 '),(1,'Record 414','Record 418'),
                                 (2,'2 of 127','1 of 127'),(2,'8.5309%','8.5310%')):
        altered = src.copy()
        altered[field] = src[field].replace(before,after)
        try:
            verify(*altered)
        except (AssertionError,KeyError):
            pass
        else:
            raise AssertionError('incorrect report accepted')
    print('PASS count, maximum cycle, two ratio intervals, four corrupted reports')
