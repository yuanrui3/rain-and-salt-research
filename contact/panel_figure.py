"""Illustrate the first lost-component witness from the prior search."""
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
from test_phase_channels import reconstruct

SITES = (0,1,2,3,4,5,13,15)
COLS = [(i,3) for i in SITES]+[(0,0),(4,1)]
PATH = (0,-1,-2)


def readings():
    with redirect_stdout(StringIO()):
        q = reconstruct()[102]
    out = np.empty((3,10,2),int)
    for t,z in enumerate(PATH):
        for k,d in enumerate((-15,15)):
            v = q[19+z+d]-q[18+z+d]
            out[t,:,k] = [v[i,j] for i,j in COLS]
    return out


def draw(data):
    ink,teal,orange = '#123445','#006760','#a34220'
    rows = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="562" viewBox="0 0 1120 562">',
            '<title>Two sites distinguish the shifts at the first visit</title>',
            '<desc>On phase 102, roughness at site 15 and normal x at site 0 differ at offset zero. At least one survives a single site loss.</desc>',
            '<rect width="1120" height="562" fill="#faf9f4"/>',
            f'<g font-family="DejaVu Sans, sans-serif" fill="{ink}">']
    def text(x,y,words,size=18,bold=False,center=False,color=ink):
        anchor = 'middle' if center else 'start'
        weight = 700 if bold else 400
        rows.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{words}</text>')
    text(38,46,'One missing site cannot hide both differences',31,True)
    text(38,81,'Each cell compares two shifts on surface 102. Left value for −15, right value for +15.',20)
    text(518,129,'ROUGHNESS',16,True,True,teal)
    text(970,129,'NORMAL',16,True,True,orange)
    text(38,166,'Offset',18,True)
    for j,(site,c) in enumerate(COLS):
        x = 203+j*90
        title = str(site) if c==3 else str(site)+' · '+'xy'[c]
        text(x,166,title,18,True,True)
    for t,z in enumerate(PATH):
        y = 184+t*75
        text(38,y+40,str(z).replace('-','−'),23,True)
        for j,(a,b) in enumerate(data[t]):
            x = 203+j*90
            colour = ('#e4e9e7' if a==b else teal if j<8 else orange)
            rows.append(f'<rect x="{x-41}" y="{y}" width="82" height="64" rx="6" fill="{colour}"/>')
            label = f'{a} | {b}'.replace('-','−')
            text(x,y+40,label,21,a!=b,True,ink if a==b else '#ffffff')
    text(38,452,'At offset 0, site 15 differs in roughness and site 0 differs in normal x.',22,True)
    text(38,491,'Omit normal x and the two shifts can look identical. Lose site 15 on the first visit and site 4',19)
    text(38,520,'on the last. The middle visit already agrees everywhere in this panel.',19)
    rows.append('</g></svg>')
    return chr(10).join(rows)+chr(10)


if __name__=='__main__':
    print(draw(readings()),end='')
