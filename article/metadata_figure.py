"""Read the exact cuts and the clock report. Draw the two lighting counts."""
from fractions import Fraction as F
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent


def rows(path):
    return [s.split() for s in (HERE.parent/path).read_text().splitlines()]


def values():
    raw = rows('staf/ring-cut.txt')
    def parse(s):
        return (F(s.lstrip('>=')),s.startswith('>='))
    cuts = [[parse(row[-1]) for row in raw if row[0]==n and len(row)==6
             and row[1].isdigit()] for n in ('4','5')]
    assert len(cuts[0])==16 and cuts[0]==cuts[1]
    v = sorted(cuts[0])
    assert v[:2]==[(F(1),True)]*2 and all(x>1 and not eq for x,eq in v[2:])
    assert len(set(v[2:]))==14
    counts = {}
    for row in rows('staf/ring-ratio.txt'):
        if len(row)!=5 or row[0] not in ('4','5'):
            continue
        n,r,pairs,distinct,_ = row
        r = F(r)
        assert sum(r<x or (r==x and not eq) for x,eq in v)==int(distinct)
        counts[int(n),r] = int(pairs)
    assert all(counts[n,F(1)]==5 for n in (4,5))
    bars = [counts[n,F(21,19)] for n in (4,5)]
    assert bars==[566,395]
    pulse = next(row for row in rows('heat-action/pulse-offset.txt') if row[0]=='176')
    assert pulse[1:]==['351/352','351/352','1521/1408','1755/1408','0','1/2']
    assert ['4','8','both','28','AB1r/BA1r'] in rows('staf/ring-reference.txt')
    text = (HERE/'ReadingMetadata.md').read_text()
    for token in ('**14 surfaces**','**six**','**171 of 566**','28 of 36',
                  '**351/352 to 1,755/1,408**','(metadata.svg)'):
        assert token in text
    return [r for r,eq in v[2:]],bars


def draw(cuts,bars):
    ink,blue,green,light = '#142e45','#245aa2','#07705a','#dce5eb'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="560" viewBox="0 0 1100 560" role="img" aria-labelledby="title desc">',
           '<title id="title">When can the weather order be recovered?</title>',
           '<desc id="desc">The same fourteen surfaces lose separation at the same gain thresholds under four or five lamps. With gains free, 566 candidate pairs can match under four lamps and 395 under five.</desc>',
           '<rect width="1100" height="560" fill="white"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']
    def label(x,y,s,size=17,color=ink,weight=400,anchor='start'):
        out.append(f'<text x="{x:.2f}" y="{y:.2f}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{s}</text>')
    def line(x,y,u,v):
        out.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{u:.2f}" y2="{v:.2f}" stroke="{light}" stroke-width="1.5"/>')
    label(38,46,'An extra lamp removes matches but leaves the first ambiguity',29,weight=700)
    label(38,80,'16 synthetic surfaces   ·   36 opposing pairs per surface   ·   8-bit readings   ·   1% relative error allowance',18)
    label(38,139,'Surfaces with no ambiguous pair',22,weight=700)
    label(38,169,'The four- and five-lamp results coincide.',17,blue)
    def x(r):
        return 86+49000*float(r-1)
    def y(n):
        return 418-14*n
    for n in range(0,17,4):
        line(86,y(n),576,y(n))
        label(71,y(n)+5,n,16,anchor='end')
    for i in (0,25,50,75,100):
        pos = x(F(10000+i,10000))
        label(pos,444,f'{1+i/10000:.4f}',15,anchor='middle')
    pts = [(86,y(14))]
    for i,r in enumerate(cuts):
        pts.extend([(x(r),y(14-i)),(x(r),y(13-i))])
    pts.append((576,y(0)))
    out.append('<polyline stroke="'+blue+'" stroke-width="3.5" fill="none" points="'+' '.join(f'{u:.3f},{v:.3f}' for u,v in pts)+'"/>')
    label(331,480,'Largest allowed ratio of two gains',17,weight=700,anchor='middle')
    line(613,120,613,488)
    label(650,139,'Ambiguous pairs out of 576',22,weight=700)
    label(650,169,'Each gain can range from 0.95 to 1.05.')
    for count,caption,top,color in zip(bars,['Four lamps','Five lamps'],[230,340],[blue,green]):
        label(650,top,caption,18,weight=700)
        label(1050,top,count,20,color,700,'end')
        for value,fill in ((576,light),(count,color)):
            out.append(f'<rect x="650" y="{top+13}" width="{400*value/576:.3f}" height="37" fill="{fill}"/>')
    label(650,452,'171 fewer ambiguous pairs',21,green,700)
    label(38,529,'The left panel shows the first loss of separation. At each drop the upper value applies at exact equality.',16)
    out += ['</g>','</svg>']
    return '\n'.join(out)


if __name__=='__main__':
    svg = draw(*values())
    root = ET.fromstring(svg)
    path, = [e for e in root.iter() if e.tag.endswith('polyline')]
    assert len(path.attrib['points'].split())==30
    print(svg)
