"""Cross-check plotted points and the manuscript's binary decisions."""
from xml.etree import ElementTree as ET
from coherence_table import parse
from coherence_report import HERE,report
from coherence_figure import draw


def verify(lines,svg,text):
    rows = parse(lines)
    assert draw(rows)==svg and report(rows)==text
    figure = ET.fromstring(svg)
    paths = {e.attrib['id']:e.attrib['points'].split() for e in figure.iter()
             if e.tag.endswith('}polyline')}
    assert len(paths)==16
    # Calibrate the vertical scale from its upper tick.
    ticks = [e for e in figure.iter() if e.tag.endswith('}text') and e.get('x')=='88']
    assert len(ticks)==5
    cap = float(ticks[-1].text)
    for line in lines:
        tokens = line.split()
        if tokens[0]!='analytic' or tokens[3]!='plane':
            continue
        key = 'p'+tokens[1]+tokens[2]
        pts = paths.pop(key)
        for i,t in enumerate((4,5,8,9)):
            x,y = map(float,pts[i].split(','))
            assert x==170+222*i
            assert abs((293-y)/137-float(tokens[t])*1e6/cap)<1e-7
        if key=='p00':
            p = tokens[12]=='win' and tokens[13]=='win' and tokens[15]=='loss'
            q = tokens[14]=='win' and tokens[15]=='loss'
            assert ('CoherencePlan.md) **passed**' in text)==p
            assert ('cross-block products **passed**' in text)==q
    assert not paths
    assert sum(s.startswith('|') for s in text.splitlines())==18


if __name__=='__main__':
    verify((HERE/'coherence.txt').read_text().splitlines(),
           (HERE/'coherence.svg').read_text(),(HERE/'CoherenceResults.md').read_text())
