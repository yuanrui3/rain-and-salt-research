"""Registered gap and attainable upper limits on the two distinct contact states."""
from pathlib import Path

HERE=Path(__file__).resolve().parent
def figure():
    ink='#142e42'
    gray='#425a6c'
    green='#00645b'
    orange='#b44710'
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="1070" height="550" viewBox="0 0 1070 550" role="img">',
         '<title>Which wrong joins can reverse the material comparison?</title>',
         '<desc>Without the check, five of eight state and phase combinations permit a reversal. No checked maximum crosses zero.</desc>',
         '<rect width="1070" height="550" fill="white"/>']
    def text(x,y,s,size=16,color=ink,bold=400,align='start'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-family="sans-serif" font-weight="{bold}" fill="{color}" text-anchor="{align}">{s}</text>')
    def mark(x,y,type_):
        if type_==0:
            out.append(f'<circle cx="{x:.4f}" cy="{y}" r="5" fill="{ink}"/>')
        elif type_==1:
            out.append(f'<rect x="{x-5:.4f}" y="{y-5}" width="10" height="10" fill="{green}"/>')
        else:
            out.append(f'<path d="M{x:.4f} {y-7} l7 7 -7 7 -7 -7Z" fill="{orange}"/>')
    text(30,39,'A wrong join can reverse the ranking on some materials',27,ink,700)
    text(30,69,'Table minus neural normal error, in millionths. Each maximum allows a different one-step assignment.',17,gray)
    for i,(x,s) in enumerate([(38,'Correct site IDs'),(250,'Maximum with code check'),(572,'Maximum without check')]):
        mark(x,104,i)
        text(x+16,110,s)
    data=[l.split() for l in (HERE/'linkage-phase.txt').read_text().splitlines()[1:] if not l.startswith('summary')]
    for panel,time in enumerate(['3','7']):
        start=128+panel*500
        def pos(v):
            return start+(v+130)*2
        text(start,157,time+' seconds',19,ink,700)
        out.append(f'<rect x="{pos(0)}" y="185" width="130" height="267" fill="#fff4e8"/>')
        for v in [-120,-80,-40,0,40]:
            x=pos(v)
            stroke=ink if v==0 else '#d4dfe5'
            out.append(f'<path d="M{x} 185 V452" stroke="{stroke}"/>')
            text(x,476,str(v).replace('-','−'),14,gray,400,'middle')
        text(pos(32),178,'Reversal',14,orange,700,'middle')
        for i,row in enumerate(r for r in data if r[1]==time):
            y=218+66*i
            text(start-18,y+5,row[0],16,ink,600,'end')
            for j,col in enumerate([2,7,5]):
                mark(pos(float(row[col])*1e6),y+(j-1)*14,j)
    text(30,156,'Phase',15,gray)
    text(30,521,'Synthetic grid, 221 sites. The eight-second state repeats seven seconds. Rankings describe error, not visibility.',16,gray)
    return '\n'.join(out+['</svg>'])

if __name__=='__main__':
    print(figure())
