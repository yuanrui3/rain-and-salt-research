"""Plot the two observations certifying the primary bound."""
from fractions import Fraction as Q
from pathlib import Path
from report import parse

HERE = Path(__file__).resolve().parent
INK, SECOND = '#102f37','#43636b'


def label(x, y, value, size=18, weight=400, colour=INK, anchor='start'):
    print(f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
          f'font-size="{size}" font-weight="{weight}" fill="{colour}">{value}</text>')


def pos(ratio):
    return f'{float(190+(ratio-Q(1,4))*2200):.4f}'


def draw(text):
    record, = [group for group in parse(text,679) if group[0] == 'reported']
    upper, lower = record[4]
    assert upper[:2] == (470,650) and lower[:2] == (650,470)
    a,b = 1/lower[3],upper[3]
    k = Q(21,19)
    left,right = a*k,b/k
    assert left < right and a > 0
    print('<svg xmlns="http://www.w3.org/2000/svg" width="1020" height="395" viewBox="0 0 1020 395">')
    print('<title>Two readings at the same recorded soil moisture</title>')
    print('<desc>Each segment gives the ratios of the 470 nm and 650 nm bands '
          'consistent with five percent relative error in both bands. The segments do not overlap.</desc>')
    print('<rect width="1020" height="395" fill="#f6f9f7"/>')
    print('<g font-family="Arial, Helvetica, sans-serif">')
    label(35,47,'Changing brightness alone cannot match both readings',28,700)
    label(35,82,'Both observations have the same moisture reading. Each band can vary by up to 5%.',20,400,SECOND)
    for i in range(5,13):
        x = pos(Q(i,20))
        print(f'<path d="M{x} 126V290" stroke="#d8e3df" stroke-width="1"/>')
        label(x,318,f'{i/20:.2f}',16,400,SECOND,'middle')
    start,stop = pos(left),pos(right)
    print(f'<rect x="{start}" y="125" width="{float(stop)-float(start):.4f}" height="165" fill="#f5e4cf"/>')
    label(f'{(float(start)+float(stop))/2:.4f}',211,'No overlap',16,600,'#784017','middle')
    for y, row, val, col in [(160,lower[2],a,'#146b64'),(252,upper[2],b,'#394e87')]:
        first, last = pos(val/k), pos(val*k)
        assert Q(1,4) < val/k < val*k < Q(3,5)
        label(35,y+7,f'Record {row}',20,600,col)
        print(f'<path d="M{first} {y}H{last}" stroke="{col}" stroke-width="6"/>')
        for x,ratio in [(first,val/k),(last,val*k)]:
            print(f'<path d="M{x} {y-11}v22" stroke="{col}" stroke-width="3"/>')
            label(x,y-18,f'{float(ratio):.3f}',16,600,col,'middle')
        print(f'<circle cx="{pos(val)}" cy="{y}" r="7" fill="{col}" stroke="white" stroke-width="2"/>')
    label(575,350,'Ratio of the 470 nm and 650 nm bands',18,600,INK,'middle')
    label(35,382,'Dots show recorded ratios. Lines show allowed ratios for a common spectral shape.',17,400,SECOND)
    print('</g></svg>')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    draw((HERE/'products.txt').read_text(encoding='ascii'))
