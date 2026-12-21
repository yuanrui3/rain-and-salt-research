"""Spatial distribution of error at the prespecified analytic time."""
from pathlib import Path
import numpy as np
from test_trace import fields, same
from report import parse
import edge_code as ec
from trace import inputs, slopes, rebuild


def maps():
    normals, = [array for t, mat, array in inputs() if t == 12 and mat == 'analytic']
    scores = parse(Path(__file__).with_name('scores.txt').read_text())
    out = []
    for incoming in (False, True):
        e, _ = fields(normals, incoming)
        g, _ = ec.project(e)
        rows = scores[12, 'analytic', 'in' if incoming else 'out'][1]
        for name in ('Zero', 'Limit', 'Direct', 'Cosine', 'Split'):
            if name == 'Zero':
                v = np.zeros_like(e)
            elif name == 'Limit':
                v = g
            else:
                v = ec.decode(name, ec.encode(name, e))
            n = rebuild(slopes(normals[0]), v, incoming)
            err = np.linalg.norm(n-normals[1], axis=1).reshape(17, 13)
            value = float(rows[name][1])
            same(np.sqrt(np.mean(err**2)), value)
            out.append((err, value))
    return out


def draw(data):
    ink = '#163545'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1110" height="596" '
           'viewBox="0 0 1110 596" role="img" aria-labelledby="title desc">',
           '<title id="title">Normal vector errors, twelve seconds into the stamp trace</title>',
           '<desc id="desc">Identical colour scale for both ways of assigning slopes to edges. '
           'The first column shows the magnitude of the change being encoded.</desc>',
           '<rect width="1110" height="596" fill="white"/>']

    def label(x,y,text,size=16,bold=False,align='start'):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" '
                   f'font-family="Arial,sans-serif" font-weight="{700 if bold else 400}" '
                   f'fill="{ink}">{text}</text>')

    def box(x,y,w,h,v):
        start, end = (241,246,247), (7,70,82)
        rgb = ''.join(f'{round((1-v)*a+v*b):02x}' for a,b in zip(start,end))
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#{rgb}"/>')

    peak = max(float(grid.max()) for grid,_ in data)
    label(26,36,'Where does the stored stamp differ from the original?',26,True)
    label(26,66,'Analytic material at 12 seconds. Each square shows a site’s normal vector error. Values below each map are RMS × 1,000.',16)
    for i, title in enumerate(('No change','Best slope fit¹','Direct','Cosine','Split')):
        label(192+i*203,103,title,18,True,'middle')
    for k, (grid, rms) in enumerate(data):
        row, col = divmod(k, 5)
        x, y = 107+203*col, 119+191*row
        if not col:
            label(20, y+69, ('Outgoing','Incoming')[row],15,True)
        for i,j in np.ndindex(grid.shape):
            box(x+i*10, y+(12-j)*10, 10, 10, (float(grid[i,j])/peak)**.5)
        label(x+85,y+155,f'{1000*rms:.4f}',17,True,'middle')
    for k in range(100):
        box(46+2*k,515,2,15,(k/99)**.5)
    label(25,528,'0')
    label(255,528,f'{peak:.5f}   normal vector error   ·   square-root colour scale',16)
    label(26,568,'¹ Unquantized height fit minimizing squared slope error. Direct, Cosine and Split each use 214 bytes. The first column omits the stamp.',15)
    return '\n'.join(svg+['</svg>'])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(draw(maps()))
