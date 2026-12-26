"""Rebuild the primary neural passing sets using integer ticks and direct contrasts."""
from fractions import Fraction as Q
from pathlib import Path
import numpy as np
from offset_material_score import collect


def ticks(fields,scale):
    values = []
    for idx,value in np.ndenumerate(fields):
        a,b = float(value).as_integer_ratio()
        if idx[-1]!=3:
            a,b = a+b,2*b
        assert scale%b==0
        values.append(255*a*(scale//b))
    return values


def runs():
    arrays = []
    def observe(order,name,z,a,b,mask,dry):
        if name=='neural':
            arrays.append((order,a))
    collect(observe)
    assert [order for order,_ in arrays]==['stamp first','wash first']
    fields = np.stack([a for _,a in arrays])
    scale = 2*max(float(x).as_integer_ratio()[1] for x in fields.flat)
    values = ticks(fields,scale)
    edges = sorted({0,scale,*((-v)%scale for v in values)})
    lookup = {v:i for i,v in enumerate(edges)}
    base = np.array([v//scale for v in values]).reshape(fields.shape)
    flips = np.array([lookup[(-v)%scale or scale] for v in values]).reshape(fields.shape)
    bands = [[],[],[]]
    for i,(l,r) in enumerate(zip(edges,edges[1:])):
        a = base+(flips<=i)
        d = a[:,1,1]+a[:,0,0]-a[:,1,0]-a[:,0,1]
        j = ((d[:,:,:3]!=0).any(axis=2)&(d[:,:,3]!=0)).sum(axis=1)
        if 2*l<=scale<2*r:
            assert tuple(j)==(37,41)
        for band,n in zip(bands,(*j,min(j))):
            if n>=37:
                if band and band[-1][1]==l:
                    band[-1] = (band[-1][0],r)
                else:
                    band.append((l,r))
    fractions = [Q(sum(r-l for l,r in band),scale) for band in bands]
    rows = [line.split('|') for line in Path(__file__).with_name('OffsetPhaseResults.md').read_text().splitlines()
            if line.startswith('| Primary | neural |')]
    assert len(rows)==2
    for q,cell in zip(fractions,[rows[0][7],rows[1][7],rows[0][8]],strict=True):
        assert abs(q-Q(cell.strip()))<=Q(1,200000000)
    assert rows[0][8]==rows[1][8]
    return bands,scale,fractions


def draw():
    bands,scale,shares = runs()
    print('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 330" role="img" aria-labelledby="title desc">')
    print('<title id="title">Where both stored channels change at a majority of sites</title>')
    print('<desc id="desc">The half-up threshold passes both orders. Only 4.91 percent of all thresholds do.</desc>')
    print('<rect width="960" height="330" fill="#f5f7f5"/>')
    print('<g font-family="Helvetica,Arial,sans-serif" fill="#153c41">')
    print('<text x="28" y="38" font-size="23" font-weight="bold">Which thresholds pass the neural majority test?</text>')
    print('<text x="28" y="68" font-size="16">Filled intervals show where at least 37 of 73 stamped sites change in both channels.</text>')
    for i,(label,band,q) in enumerate(zip(('Stamp first','Wash first','Both orders'),bands,shares)):
        y = 104+i*54
        print(f'<text x="28" y="{y+19}" font-size="18">{label}</text>')
        print(f'<rect x="170" y="{y}" width="650" height="26" fill="#dae3e2"/>')
        color = '#186e74' if i<2 else '#163e58'
        for l,r in band:
            print(f'<rect x="{170+650*l/scale:.6f}" y="{y}" width="{650*(r-l)/scale:.6f}" height="26" fill="{color}"/>')
        print(f'<text x="932" y="{y+19}" font-size="18" text-anchor="end">{float(q):.2%}</text>')
    print('<path d="M495 91V245" stroke="#bc4a20" stroke-width="2" stroke-dasharray="4 3"/>')
    for i,label in enumerate(('0','0.25','0.5','0.75','1')):
        print(f'<text x="{170+162.5*i}" y="267" font-size="16" text-anchor="middle">{label}</text>')
    print('<text x="495" y="306" font-size="16" text-anchor="middle">Common threshold t in floor(u + t). Dashed line marks round half up.</text></g></svg>')


if __name__=='__main__':
    draw()
