"""Draw storage and shading errors from two published tables."""
from decimal import Decimal as D
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODES = ('Midpoint','Bit 1','Bit 4','Bit 8','One heat')
NAMES = ('Equal blend','1-bit weights','4-bit weights','8-bit weights','Single heat')


def data(risk,packing):
    def rows(text):
        return [[s.strip().replace(',','') for s in line.strip('|').split('|')]
                for line in text.splitlines() if line.startswith('| ')]
    head,fields = risk.split('## Normal chord')
    norm,rough = fields.split('## Roughness')
    cost = {r[0]:int(r[2]) for r in rows(head) if r[0] in MODES}
    raw, = [int(r[1]) for r in rows(packing) if r[0]=='Raw']
    packed, = [int(r[1]) for r in rows(packing) if r[0]=='Interleaved']
    assert cost['One heat']==raw and 0<packed<raw
    cost['One heat'] = packed
    channels = []
    for section in (norm,rough):
        pairs = [r for r in rows(section) if r[0]=='All' and r[1] in MODES]
        assert tuple(r[1] for r in pairs)==MODES
        channels.append({name:(D(rms),D(peak)) for _,name,peak,rms in pairs})
    return [(cost[k],*channels[0][k],*channels[1][k]) for k in MODES]


def figure(values):
    w,h = 1220,570
    ink,muted,teal,orange = '#102c3d','#405968','#006e69','#a34518'
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
           '<title id="title">Shared storage and shading error after a saved pond reloads</title>',
           '<desc id="desc">Five layouts on three synthetic cooling forecasts. The packed single heat has the smallest RMS and the largest peak errors. Bars start at zero, with lower values better.</desc>',
           '<rect width="100%" height="100%" fill="#f7faf9"/>',
           '<g font-family="Arial, Helvetica, sans-serif" font-variant-numeric="tabular-nums">']
    def text(x,y,label,size=16,color=ink,weight=400,anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(str(label))}</text>')
    def rect(x,y,width,height,color):
        svg.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="2" fill="{color}"/>')
    text(32,36,'SYNTHETIC POND   /   3 FORECASTS   /   721 RETURN TIMES',14,teal,700)
    text(32,79,'Which error matters after a reload?',32,ink,700)
    text(32,108,'Every layout saves two bytes per liquid cell. Bars start at zero and use a separate scale in each column.',18,muted)
    specs = [(202,174,'Shared bytes',260000),(471,91,'RMS',8),(656,91,'Peak',550),
             (842,91,'RMS',50),(1027,91,'Peak',2200)]
    text(32,180,'Layout',17,ink,700)
    for x,label in [(202,'STORAGE'),(471,'NORMAL CHORD  ×  10⁶'),(842,'ROUGHNESS  ×  10⁶')]:
        text(x,149,label,14,muted,700)
    for x,width,name,cap in specs:
        text(x,180,name,17,ink,700)
    for i,(label,row) in enumerate(zip(NAMES,values,strict=True)):
        y = 216+i*52
        color = orange if i==4 else teal
        if i==4:
            rect(18,y-28,1184,50,'#fbeee4')
        text(32,y+3,label,18,color,700)
        for j,(v,(x,width,name,cap)) in enumerate(zip(row,specs,strict=True)):
            measure = D(v) if j==0 else v*10**6
            assert 0<measure<=cap
            length = measure*width/cap
            rect(x,y-10,width,12,'#dbe4e5')
            rect(x,y-10,f'{length:.3f}',12,color)
            printed = f'{v:,}' if j==0 else f'{measure:.3f}' if name=='RMS' else f'{measure:.2f}'
            text(x+width+(80 if j==0 else 73),y+2,printed,16,ink,600,'end')
    text(32,484,'Single heat uses 30,723 losslessly packed records. Blends use 2,218 intervals. Weighted rows include the stored weights.',16,muted)
    text(32,511,'RMS takes the square root after averaging squared errors over initial heat, time, sites and forecasts. Peak is the maximum.',16,muted)
    text(32,538,'These numerical errors do not establish visibility. The layouts also differ in how they reconstruct a state.',16,muted)
    return '\n'.join(svg+['</g>','</svg>'])


if __name__=='__main__':
    print(figure(data((ROOT/'return-risk/Results.md').read_text(),
                      (ROOT/'ordered-save/Results.md').read_text())))
