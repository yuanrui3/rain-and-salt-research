"""Signed differences in the primary comparison, in millionths of RMS."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def changes():
    out = {}
    for line in (HERE/'transfer.txt').read_text().splitlines():
        model,event,e,x,m,*r = line.split()
        if (event,e,m)==('Dry','1','levels'):
            assert r[4] == r[9] == '1'
            out[model,int(x)] = (int(r[2])-int(r[7]))*10**6/2**64
    for line in (HERE/'continuation.txt').read_text().splitlines():
        event,e,x,m,*r = line.split()
        if (event,e,m)==('Dry','1','levels'):
            out['analytic',int(x)] = (int(r[6])-int(r[8]))*10**6/2**64
    assert len(out)==39
    return out


def figure():
    values = changes()
    dark,muted = '#142e3c','#445c69'
    print('<svg xmlns="http://www.w3.org/2000/svg" width="900" height="442" viewBox="0 0 900 442" role="img" aria-labelledby="title desc">')
    print('<title id="title">Change in worst-case normal error after saving two drying histories</title>')
    print('<desc id="desc">All four sets improve with the analytic map. The network gets worse on all four. The table improves on two.</desc>')
    print('<rect width="900" height="442" fill="#fafbf8"/>')
    def text(x,y,s,size=15,colour=dark,bold=400,anchor="start"):
        print(f'<text x="{x}" y="{y}" fill="{colour}" font-family="Arial,sans-serif" font-weight="{bold}" text-anchor="{anchor}" font-size="{size}">{s}</text>')
    text(28,36,'What changed when we saved two histories?',24,dark,700)
    text(28,64,'Worst-case error with two histories minus error with one, in millionths of RMS',16,muted)
    text(28,115,'Probe position',14,muted,700)
    text(215,115,'Lower error',14,'#006957',700)
    text(855,115,'Higher error',14,'#9a421f',700,'end')
    for tick in (-1,-.5,0,.5,1):
        x = int(535+tick*320)
        colour = '#617785' if tick==0 else '#dae1e2'
        print(f'<path d="M{x} 127 V356" stroke="{colour}" stroke-width="1.3"/>')
        text(x,378,f'{tick:g}'.replace('-','−'),14,muted,400,'middle')
    series = [('analytic','Analytic','#007e76'),('neural','Network','#b6441d'),('table','Table','#47479b')]
    for i,(key,label,colour) in enumerate(series):
        icon = ('circle','rect','path')[i]
        def mark(x,y):
            attr = (f'cx="{x}" cy="{y}" r="5"' if i==0 else
                    f'x="{x-5}" y="{y-5}" width="10" height="10"' if i==1 else
                    f'd="M{x} {y-6} l6 6 -6 6 -6 -6 Z"')
            print(f'<{icon} {attr} fill="{colour}"/>')
        mark(282+186*i,411)
        text(296+186*i,416,label,15,colour,700)
        for j,(a,b,group) in enumerate([(-6,-2,'−6 to −2 cm'),(-1,1,'−1 to +1 cm'),(2,2,'+2 cm'),(3,6,'+3 to +6 cm')]):
            d = values[key,a]
            assert all(values[key,q]==d for q in range(a,b+1)) and abs(d)<1
            y = 155+57*j
            if i==0:
                text(28,y+5,group,16)
            x = round(535+d*320,2)
            y += (i-1)*15
            print(f'<path d="M535 {y} H{x}" stroke="{colour}" stroke-width="2"/>')
            mark(x,y)
    print('</svg>')


if __name__=='__main__':
    figure()
