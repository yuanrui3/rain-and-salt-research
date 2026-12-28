"""Calibration radius and storage required by a fixed registered record."""
from fractions import Fraction as F
from pathlib import Path


def main():
    lines = Path(__file__).with_name('rank-frontier.txt').read_text().splitlines()[1:]
    points = []
    for row in lines:
        fraction,label,start,size,*_ = row.split()
        r = float(F(fraction)*1000000)
        assert f'{r:.9f}'==label
        points.append((r,start,None if size=='impossible' else int(size)))
    assert [p[2] for p in points]==[7,8,9,10,11,12,None]
    ink,teal,red,grid = '#183344','#067568','#a03a2b','#dbe3e7'
    def x(r):
        return 76+.9*r
    def y(n):
        return 365-(n-7)*49
    def text(a,b,s,sz=15,col=ink,anchor='start',weight=400):
        print(f'<text x="{a}" y="{b}" font-size="{sz}" fill="{col}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>')
    def line(a,b,c,d,col=grid,w=1):
        print(f'<path d="M{a:.2f} {b} L{c:.2f} {d}" stroke="{col}" stroke-width="{w}"/>')
    def dot(a,b,filled):
        print(f'<circle cx="{a:.2f}" cy="{b}" r="4.5" fill="{teal if filled else "white"}" stroke="{teal}" stroke-width="2"/>')
    print('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1020 506" width="1020" height="506" font-family="DejaVu Sans, sans-serif">')
    print('<title>Seven bytes at unit gain, twelve just before the full panel fails</title>')
    print('<rect width="1020" height="506" fill="white"/>')
    text(34,35,'How much calibration uncertainty can the record tolerate?',24,weight=700)
    text(34,64,'Minimum number of registered bytes needed to distinguish two weather orders',17)
    end = x(points[-1][0])
    print(f'<rect x="{end:.2f}" y="98" width="{x(1000)-end:.2f}" height="290" fill="#fbeee9"/>')
    for n in range(7,13):
        line(x(0),y(n),end,y(n))
        text(59,y(n)+5,str(n),16,anchor='end')
    for t in range(0,1001,100):
        line(x(t),388,x(t),395,ink)
        text(x(t),414,str(t),14,anchor='middle')
    line(x(0),388,x(1000),388,ink)
    text(526,445,'Allowed deviation from unit gain (parts per million)',16,anchor='middle')
    for (r,kind,n),(next_r,next_kind,_) in zip(points,points[1:]):
        line(x(r),y(n),x(next_r),y(n),teal,4)
        dot(x(r),y(n),kind=='at')
        dot(x(next_r),y(n),next_kind=='after')
    line(end,98,end,388,red,2)
    text(end+17,146,'From 709.790… ppm',17,red,weight=700)
    text(end+17,175,'Even all 64 readings',16,red)
    text(end+17,198,'can match.',16,red)
    dot(82,479,True)
    text(95,484,'Endpoint included',14)
    dot(272,479,False)
    text(286,484,'Endpoint excluded',14)
    text(970,484,'Synthetic panels at five sampled times',14,anchor='end')
    print('</svg>')


if __name__=='__main__':
    main()
