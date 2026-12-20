"""Comparison of first losses on the specified discrete error grid."""
from pathlib import Path
from check_curves import read

LABELS = ('Endpoint','Action response','Interaction','Roughness','Normal vector','Sign loss')


def draw(text):
    results,_ = read(text)
    data = [v for (t,base,_),v in results.items() if t=='2' and base=='adaptive']
    ink,gray = '#1c3442','#455966'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 519">',
           '<title>First error rate where saving order no longer beats five adaptive frost bits.</title>',
           '<rect width="1000" height="519" fill="#fbfbf7"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']
    def label(x,y,text,size=16,color=ink,align='start',weight=400):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{align}" '
                   f'font-weight="{weight}" fill="{color}">{text}</text>')
    def pin(x,y,k):
        if k==0:
            out.append(f'<circle cx="{x}" cy="{y}" r="5.3" fill="#007662"/>')
        elif k==1:
            out.append(f'<path d="M{x} {y-7} l7 7 -7 7 -7 -7Z" fill="#29509b"/>')
        else:
            out.append(f'<rect x="{x-5}" y="{y-5}" width="10" height="10" fill="#b14a18"/>')
    label(31,39,'How often can the saved order be wrong before its advantage disappears?',24,ink,'start',700)
    label(31,69,'First tested error rate where four frost bits plus order cease to beat five adaptive frost bits. Two-second replay.',16,gray)
    for i,(x,name) in enumerate([(44,'Exclusive errors'),(245,'Independent errors'),(472,'Shared errors')]):
        pin(x,104,i)
        label(x+15,110,name)
    out.append('<path d="M682 104 H725" stroke="#bdcbd0" stroke-width="11"/>')
    label(740,110,'Range across pairings')
    def px(p):
        return 200+float(p)*21
    for tick in range(0,36,5):
        x = px(tick)
        out.append(f'<path d="M{x} 137 V448" stroke="#d6dee0"/>')
        label(x,471,str(tick)+'%',15,gray,'middle')
    for i,(name,(_,_,points,_,status)) in enumerate(zip(LABELS,data,strict=True)):
        assert status=='agree'
        x = [px(int(n)*100/1024) for n in points]
        assert 200<=min(x)==x[-1]<=max(x)==x[-2]<=935
        y = 161+52*i
        label(31,y+5,name,16,ink,'start',700 if i in (2,5) else 400)
        out.append(f'<path d="M{x[-1]} {y} H{x[-2]}" stroke="#bdcbd0" stroke-width="11"/>')
        for j in range(3):
            pin(x[j],y+(j-1)*13,j)
    label(31,503,'Each history has the same chance of a wrong flag. The pairing determines how often both histories are wrong together.',15,gray)
    return '\n'.join(out+['</g></svg>'])


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(draw(Path(__file__).with_name('results.txt').read_text('ascii')))
