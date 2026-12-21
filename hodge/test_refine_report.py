from xml.etree import ElementTree as ET
from refine_report import report
from refine_figure import draw
from refine_table import HERE,parse


def verify(lines,svg,text):
    values,_ = parse(lines)
    assert draw(values)==svg and report(lines)==text
    root = ET.fromstring(svg)
    dots = {e.get('id'):tuple(map(float,e.get('transform')[10:-1].split()))
            for e in root.iter() if e.get('id')}
    assert len(dots)==96
    quadrants = [(int(e.get('x')),int(e.get('y')),int(e.get('width')),int(e.get('height')))
                 for e in root.iter() if e.get('fill')=='#e4f1eb']
    assert quadrants==[(x-134,308,134,125) for x in (220,574,928)]
    labels = {(int(e.get('x')),int(e.get('y'))):e.text for e in root.iter()
              if e.tag.endswith('}text')}
    data = {}
    for line in lines:
        p = line.split()
        if p[0]=='score':
            data[tuple(p[1:5])] = list(map(float,p[-4:]))
    primary = True
    for control in ['Original','Site']:
        wins = trades = 0
        for (m,x,y,mode),a in data.items():
            if mode!='Area':
                continue
            b = data[m,x,y,control]
            for j in (0,1):
                win = b[2+j]-a[2+j]>1e-12
                wins += int(win)
                trades += int(win and a[j]-b[j]>1e-12)
                if (m,x,y)==('analytic','0','0'):
                    primary &= win
                if control=='Original':
                    centre = dict(analytic=220,table=574,neural=928)[m]
                    u,v = dots.pop(f'{m}-{x}{y}-{j}')
                    scale_x = float(labels[centre+134,461])
                    scale_y = float(labels[centre-142,188])
                    assert abs((u-centre)/134-1000*(a[j]-b[j])/scale_x)<1e-7
                    assert abs((308-v)/125-1000*(a[j+2]-b[j+2])/scale_y)<1e-7
        assert f'Against {control}, Area won {wins} of 96 footprint comparisons. In {trades} of those wins' in text
    assert not dots
    assert ('RefinePlan.md) passed.' in text)==primary
    assert sum(s.startswith('|') for s in text.splitlines())==19


if __name__=='__main__':
    verify((HERE/'refine.txt').read_text().splitlines(),
           (HERE/'refine.svg').read_text(),(HERE/'RefineResults.md').read_text())
