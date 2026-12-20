"""Plot certified depth-eight cells. Same orientation and scale in all panels."""
from collections import Counter
from itertools import groupby
from xml.sax.saxutils import escape

import numpy as np

from area import sign, split
from corners import QUADRANTS, area
from study import active_fields

COLOURS = ('#06756f', '#bd5124', '#bfcfda', '#fffdf6', '#47336d')
LABELS = ('Network wins all', 'Table wins all', 'Mixed winners', 'Unresolved', 'Tied channel')
SETS = ((0,1), (2,3), (0,1,2,3))
SIZE = 512


def category(word, axes):
    symbols = {word[i] for i in axes}
    if '0' in symbols:
        return 4
    if '?' in symbols:
        return 3
    if len(symbols) > 1:
        return 2
    return int('+' in symbols)


def atlas(active):
    maps = np.full((3,SIZE,SIZE), 255, dtype=np.uint8)
    def draw(fields, x, y, dx, dy, width):
        word = ''.join(map(sign,fields))
        if width == 1 or '?' not in word:
            x0, x1 = sorted((x,x+dx*width))
            y0, y1 = sorted((y,y+dy*width))
            for panel,axes in enumerate(SETS):
                maps[panel,y0:y1,x0:x1] = category(word,axes)
        else:
            half = width//2
            for i,v in enumerate(zip(*(split(f) for f in fields),strict=True)):
                draw(v, x+dx*half*(i%2), y+dy*half*(i//2), dx, dy, half)
    for a,b in QUADRANTS:
        fields = [(f[0,0],f[a,0],f[0,b],f[a,b]) for f in active]
        draw(fields,256,256,a,-b,256)
    counts = area(active,8)
    for panel, axes in enumerate(SETS):
        expected = Counter()
        for word,n in counts.items():
            expected[category(word, axes)] += n
        assert np.bincount(maps[panel].ravel(),minlength=5).tolist() == [
            expected[i] for i in range(5)]
    return maps


def paths(matrix):
    # Consecutive identical rows share a single set of rectangles.
    chunks = [[] for _ in COLOURS]
    y = 0
    for row,group in groupby(map(bytes,matrix)):
        h = len(list(group))
        x = 0
        for k, run in groupby(row):
            w = len(list(run))
            chunks[k].append(f'M{x} {y}h{w}v{h}h-{w}Z')
            x += w
        assert x == SIZE
        y += h
    assert y == SIZE
    for colour, runs in zip(COLOURS,chunks,strict=True):
        if runs:
            yield f'<path fill="{colour}" d="{"".join(runs)}"/>'


def figure(active):
    panels = atlas(active)
    ink = '#142e3c'
    grey = '#415968'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1140" height="626" '
           'viewBox="0 0 1140 626" role="img">',
           '<title>Material rankings across shared translations</title>',
           '<desc>Left and middle require wins on roughness and normals. '
           'Right requires all four wins at one translation. '
           'Axes show horizontal and vertical reference offsets in millimetres.</desc>',
           '<rect width="1140" height="626" fill="#f9faf7"/>']
    def text(x,y,label,size=15,weight=400,colour=ink,anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" font-family="Helvetica, Arial, sans-serif" '
                   f'font-size="{size}" font-weight="{weight}" fill="{colour}" '
                   f'text-anchor="{anchor}">{escape(label)}</text>')
    text(36,42,'Which material wins at the same alignment?',29,700)
    text(36,70,'Each point shifts the reference for both branches. Compare roughness and shading normals at that same point in every panel.',16,400,grey)
    for x,name,c in zip((37,272,497,710,893),LABELS,COLOURS,strict=True):
        svg.append(f'<rect x="{x}" y="95" width="16" height="16" fill="{c}" stroke="#678092" stroke-width="0.7"/>')
        text(x+24,109,name,16,600)
    for i,(left,caption) in enumerate(zip((82,436,790),('8 seconds','12 seconds','Both times'),strict=True)):
        text(left+144,153,caption,19,700,ink,'middle')
        svg.append(f'<g transform="translate({left},174) scale(0.5625)" shape-rendering="crispEdges">')
        svg.extend(paths(panels[i]))
        svg.append('</g>')
        svg.append(f'<rect x="{left}" y="174" width="288" height="288" fill="none" stroke="#405362"/>')
        for offset,label in ((0,'−2.5'),(144,'0'),(288,'+2.5')):
            text(left+offset,486,label,14,400,grey,'middle')
            text(left-10,467-offset,label,14,400,grey,'end')
    text(570,517,'Horizontal reference offset (mm)',16,600,grey,'middle')
    svg.append('<g transform="translate(21,318) rotate(-90)">')
    text(0,0,'Vertical offset (mm)',15,600,grey,'middle')
    svg.append('</g>')
    text(36,557,'A win requires lower squared error in the change caused by contact. The right panel requires a win on both channels at both times.',15)
    text(36,585,'The maps show 512 × 512 cells. The numerical bounds also use a finer grid. Area does not represent the probability of camera error.',15,400,grey)
    return '\n'.join(svg+['</svg>'])+'\n'


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(figure(active_fields()),end='')
