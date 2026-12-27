"""Display rounded crossing locations, with expanded views of narrow regions."""
from html import escape
from xml.etree import ElementTree
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
from clip_region import run
from test_clip_region import verify


def chart(groups):
    rows = [[round(float((a+b)/2),6) for a,b,_ in group] for group in groups]
    colors = ['#00746e','#bd4f20']
    pieces = ['<svg xmlns="http://www.w3.org/2000/svg" width="980" height="462" viewBox="0 0 980 462">',
              '<title>Which training weight has lower weather contrast error?</title>',
              '<rect width="980" height="462" fill="#faf9f5"/>']
    def text(x,y,s,size=15,bold=False,anchor='start'):
        pieces.append(f'<text x="{x:.2f}" y="{y}" font-family="sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="#173442" text-anchor="{anchor}">{escape(str(s))}</text>')
    def strip(j,left,right,x,y,width,ticks):
        def pos(v):
            return x+width*(v-left)/(right-left)
        nodes = [left]+[v for v in rows[j] if left<v<right]+[right]
        for u,v in zip(nodes,nodes[1:]):
            winner = (int(j==2)+sum(t<=u for t in rows[j]))%2
            pieces.append(f'<rect x="{pos(u):.3f}" y="{y}" width="{pos(v)-pos(u):.3f}" height="26" fill="{colors[winner]}"/>')
        for t in ticks:
            text(pos(t),y+48,t,13,False,'middle')
    text(32,40,'Which training weight has lower contrast error?',24,True)
    text(32,68,'Synthetic frost at 15°   /   164 weather pairs   /   Horizontal axis shows exposure gain',15)
    for i,name in enumerate(('Higher weight wins','Lower weight wins')):
        x = 32+230*i
        pieces.append(f'<rect x="{x}" y="88" width="19" height="16" fill="{colors[i]}"/>')
        text(x+27,102,name,15,True)
    for j,label in enumerate(('Matched','Independent','Opposite')):
        y = 130+j*41
        text(32,y+19,label,16,True)
        strip(j,6,25,178,y,750,[] if j<2 else [6,8,10,12,14,16,18,20,22,24,25])
    text(32,298,'Two narrow reversals at larger scale',18,True)
    text(32,329,'Opposite timing',15,True)
    text(512,329,'Independent timing',15,True)
    strip(2,9.35,9.41,52,342,385,[9.35,9.37,9.39,9.41])
    strip(1,21.60,21.76,532,342,385,[21.6,21.64,21.68,21.72,21.76])
    text(32,433,'No further changes from gain 1/16 to 6 or from 25 to 64. Boundaries mark ties.',15)
    pieces.append('</svg>')
    result = '\n'.join(pieces)
    ElementTree.fromstring(result)
    return result


if __name__=='__main__':
    with redirect_stdout(StringIO()):
        groups = run()
    verify(groups)
    print(chart(groups))
