"""Draw the exact feasible sets. Lines join vertices of the piecewise linear bounds."""
from fractions import Fraction as F
from probe import first, halfway


def draw():
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="502" '
           'viewBox="0 0 1080 502" role="img" aria-labelledby="title desc">',
           '<title id="title">One reading can narrow the range or settle the sign</title>',
           '<desc id="desc">The endpoint interval always includes zero. The crossing-time '
           'interval is strictly positive below three minutes and strictly negative '
           'above five minutes. At four minutes it spans the original range.</desc>',
           '<rect width="1080" height="502" fill="white"/>']

    def label(x, y, text, size=15, bold=False, align='start'):
        out.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" fill="#18384a" '
                   f'font-size="{size}" text-anchor="{align}" '
                   f'font-weight="{700 if bold else 400}">{text}</text>')

    def line(x, y, right, bottom, color, dashed=False):
        style = ' stroke-dasharray="4 5"' if dashed else ''
        out.append(f'<path d="M{x} {y} L{right} {bottom}" stroke="{color}" '
                   f'stroke-width="1.5"{style}/>')

    label(30, 38, 'Which reading tells us the sign?', 26, True)
    label(30, 68, 'Each vertical slice shows every compatible value of wet-first minus dry-first. Both panels use the same speed limits.')
    for panel, (left, title, subtitle, note) in enumerate((
            (90, 'Reading after two minutes', 'Wet displacement from zero',
             'Half the original width, always including zero.'),
            (610, 'Time to reach the halfway level', 'Elapsed time in minutes and seconds',
             'Only the two outer wedges exclude zero.'))):
        label(left, 116, title, 19, True)
        if panel:
            knots = [F(t, 480) for t in (160, 180, 240, 300, 320)]
            ticks = ['2:40', '3:00', '4:00', '5:00', '5:20']
        else:
            knots = [F(t, 8) for t in (1, 2, 3)]
            ticks = ['1/8', '1/4', '3/8']
        spans = []
        for knot, tick in zip(knots, ticks):
            lo, hi = (halfway if panel else first)(F(1, 2), knot, knot)
            x = left+int(400*(knot-knots[0])/(knots[-1]-knots[0]))
            spans.append((x, int(260-440*hi), int(260-440*lo)))
            label(x, 395, tick, align='middle')
        for i, ((x, top, bottom), (end, high, low)) in enumerate(zip(spans, spans[1:])):
            fill = '#a4dcd3' if panel and i in (0, 3) else '#c9deed'
            out.append(f'<polygon points="{x},{top} {end},{high} {end},{low} {x},{bottom}" fill="{fill}"/>')
            line(x, top, end, high, '#226182')
            line(x, bottom, end, low, '#226182')
        for x, top, bottom in spans:
            line(x, 150, x, 370, '#7896a6', True)
        for y, tick in [(150, '+1/4'), (260, '0'), (370, '−1/4')]:
            label(left-12, y+5, tick, align='end')
            line(left, y, left+400, y, '#153647' if y == 260 else '#7896a6', y != 260)
        label(left+200, 424, subtitle, align='middle')
        label(left+200, 465, note, 16, True, 'middle')
    return '\n'.join(out+['</svg>'])


if __name__ == '__main__':
    print(draw())
