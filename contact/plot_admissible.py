"""Show three archived observations at a nominal centre of minus six centimetres."""
from fractions import Fraction as Q
from pathlib import Path

INK, MUTE, GREEN, ORANGE = '#162F40','#4A6374','#007A71','#B94C20'


def text(x,y,s,size=17,colour=INK,bold=400,align='start'):
    print(f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}" '
          f'font-weight="{bold}" text-anchor="{align}">{s}</text>')


def pos(t):
    return round(315+500*float(t),4)


def dot(cx,cy,colour):
    print(f'<circle cx="{cx}" cy="{cy}" r="6" fill="{colour}"/>')


def diamond(cx,cy):
    print(f'<path d="M {cx} {cy-9} l 9 9 -9 9 -9 -9 Z" fill="{ORANGE}" stroke="#fff" stroke-width="1.5"/>')


def run():
    lines = (Path(__file__).with_name('admissible.txt').read_text().splitlines())
    cases = {(r[1],r[3]):r[4:] for r in map(str.split,lines) if r[2]=='-6'}
    print('<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="462" '
          'viewBox="0 0 1040 462" font-family="Arial, sans-serif">')
    print('<title>Drying histories consistent with three reports at minus six centimetres</title>')
    print('<rect width="1040" height="462" fill="white"/>')
    text(35,40,'Can the predicted history explain the reading?',28,bold=700)
    text(35,70,'Three archived readings at the same nominal probe position (−6 cm). Each has its own feasible set.',18,MUTE)
    dot(43,105,GREEN)
    text(58,111,'Histories allowed by the reading')
    diamond(366,105)
    text(383,111,'Best single history before requiring agreement with the reading')
    for j,label in enumerate(['0','¼','½','¾','1']):
        x = 315+125*j
        text(x,155,label,17,MUTE,align='middle')
        print(f'<path d="M{x} 165 V386" stroke="#D5E2E6" stroke-dasharray="4 5"/>')
    text(940,154,'Error ratio',17,INK,600,'middle')
    for i,(key,title,detail) in enumerate([
            (('1','levels'),'Both readings','Error up to 1/256 mm each'),
            (('1','final'),'Final depth','Error up to 1/256 mm'),
            (('0','final'),'Final depth','No additive error')]):
        y = 195+83*i
        text(35,y-3,title,19,INK,600)
        text(35,y+21,detail,16,MUTE)
        print(f'<path d="M315 {y} H815" stroke="#C7D5DC" stroke-width="3"/>')
        pieces,r,p,c,t,u = cases[key]
        for span in pieces.split(','):
            a,b = map(Q,span.split(':'))
            print(f'<path d="M{pos(a)} {y} H{pos(b)}" stroke="{GREEN}" stroke-width="10"/>')
            dot(pos(a),y,GREEN)
            if a != b:
                dot(pos(b),y,GREEN)
        diamond(pos(t),y)
        text(940,y+7,f'{float(c)/float(r):.3f}×',21,INK,600,'middle')
    text(315,409,'All loss on right',16,MUTE)
    text(815,409,'All loss on left',16,MUTE,align='end')
    text(35,445,'Ratio compares worst-case roughness error for a consistent history with the unrestricted map optimum.',17)
    print('</svg>')


if __name__ == '__main__':
    run()
