"""Generate an SVG of all retained sites using the saved witness."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
with redirect_stdout(StringIO()):
    from test_join_witness import a,b,keys,link

def render():
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 475" width="1000" height="475">',
             '<title>Roughness contrast at 110 retained sites</title>',
             '<desc>Correct matches show 41 decreases. Moving 38 matches by one grid step gives 21 increases and 20 decreases. The other 69 sites stay tied.</desc>',
             '<rect width="1000" height="475" fill="#f7f7f1"/>',
             '<g font-family="Arial, Helvetica, sans-serif" fill="#152f40">']
    def text(x,y,s,size,weight=400):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}">{s}</text>')
    text(30,38,"How a one-step mismatch can reverse a count",27,700)
    text(30,68,"Change in absolute roughness contrast from 8 to 10 seconds on synthetic film",19)
    for offset,assignment,title,summary in [
            (0,{i:i for i in keys},"Correct site matches","0 increases   /   41 decreases"),
            (490,link,"38 of 110 matches moved","21 increases   /   20 decreases")]:
        text(offset+30,114,title,20,700)
        text(offset+30,140,summary,18)
        for i in sorted(keys):
            x,y = offset+252+i[0]*25, 318-i[1]*25
            j = assignment[i]
            d = b[j][1]-a[i][1]
            if abs(d)<=1e-12:
                parts.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#aab6be"/>')
            else:
                s = 1 if d>0 else -1
                color = '#ae4209' if s==1 else '#006973'
                parts.append(f'<path d="M{x} {y-s*9} l9 {s*16} h-18 Z" fill="{color}"/>')
    text(30,449,"▲ Increase       ▼ Decrease       ● Tie",17,700)
    text(520,449,"Both maps have the same mean change.",17)
    parts += ['</g>','</svg>']
    return '\n'.join(parts)+'\n'

if __name__=='__main__':
    content = render()
    if sys.argv[1:]==['--write']:
        with Path(__file__).with_name('join.svg').open('x') as stream:
            stream.write(content)
    elif sys.argv[1:] or Path(__file__).with_name('join.svg').read_text()!=content:
        raise SystemExit('unexpected arguments or figure mismatch')
    else:
        print('PASS retained-site figure')
