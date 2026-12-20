"""Slope charts for the two evaluations on each identical retained sample."""
from decimal import Decimal as D
from pathlib import Path

INK = '#132f36'
MUTED = '#45626a'
STAY = '#166963'
FLIP = '#b14b1c'
FELL = '#264670'
HERE = Path(__file__).resolve().parent


def read():
    rows = (HERE/'scores.txt').read_text(encoding='ascii').splitlines()[1:]
    data = {}
    for row in map(str.split, rows):
        key = (row[2], int(row[0]))
        if key in data or not 0 <= key[1] < 164:
            raise ValueError('unexpected storm')
        a, b = (D(row[i])*10**6 for i in (8,11))
        expected = ['H' if x > D('.001') else 'L' if x < D('-.001') else 'T'
                    for x in (a,b)]
        if expected != row[14:] or 'T' in expected or expected == ['L','H']:
            raise ValueError('review direction')
        data[key] = (a,b)
    if len(data) != 820:
        raise ValueError('missing rows')
    return data


def text(x, y, label, size=17, weight=400, color=INK, align='start'):
    print(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
          f'font-weight="{weight}" text-anchor="{align}">{label}</text>')


def panel(data, key, x, label, cap):
    centre = x+141
    left, right = centre-62, centre+84
    text(centre, 160, label, 21, 700, INK, 'middle')
    text(centre, 185, 'Eight-bit' if key.startswith('byte') else 'Continuous', 17, 400,
         MUTED, 'middle')
    y0 = 349
    for sign in (1,0,-1):
        y = y0-137*sign
        color = '#9cb5b3' if sign else INK
        print(f'<path d="M{left-7} {y}H{right+7}" stroke="{color}" stroke-width="1"/>')
        text(left-15, y+5, str(cap*sign).replace('-', '−'), 15, 400, MUTED, 'end')
    groups = {STAY: [], FELL: [], FLIP: []}
    for i in range(164):
        a,b = data[key,i]
        if max(abs(a),abs(b)) > cap:
            raise ValueError('scale exceeded')
        color = FLIP if a*b < 0 else STAY if a > 0 else FELL
        y,z = (D(y0)-137*v/cap for v in (a,b))
        groups[color].append(f'M{left} {y:.3f}L{right} {z:.3f}')
    for color, paths in groups.items():
        if paths:
            width, opacity = ('1.2','.21') if color == STAY else ('2','.90') if (
                len(paths) == 1) else ('1.3','.73')
            for path in paths:
                print(f'<path d="{path}" stroke="{color}" stroke-width="{width}" '
                      f'stroke-opacity="{opacity}"/>')
    text(left, 512, 'Fixed', 16, 600, MUTED, 'middle')
    text(right, 512, 'Refit', 16, 600, MUTED, 'middle')
    n = len(groups[FLIP])
    text(centre, 551, f'{n} reversal' + ('s' if n != 1 else ''), 21, 700, FLIP, 'middle')


def main():
    data = read()
    print('<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="632" '
          'viewBox="0 0 1120 632">')
    print('<title>How refitting changes the effect of a training penalty</title>')
    print('<desc>Each segment follows one of 164 omissions. Above zero, increasing the '
          'weight made shading more sensitive to timing. The left end uses fixed '
          'predictions. The right end also removes that pair from training.</desc>')
    print('<rect width="1120" height="632" fill="#f6f9f7"/>')
    print('<g font-family="Arial, Helvetica, sans-serif">')
    text(33, 46, 'A storm can change the predictions for other storms', 30, 700)
    text(33, 79, 'Each line omits one storm pair from scoring. At the right end, we also remove it from training.', 19, 400, MUTED)
    for x, color, label in ((33,STAY,'Drift increased'),(240,FELL,'Drift decreased'),
                            (465,FLIP,'Increase became a decrease')):
        print(f'<path d="M{x} 111h22" stroke="{color}" stroke-width="4"/>')
        text(x+31, 117, label, 17, 600, color)
    for k, (key, title, cap) in enumerate((('byte_rough','Roughness',240),
                                          ('byte_normal','Normals',32),
                                          ('continuous_rough','Roughness',30),
                                          ('continuous_normal','Normals',5))):
        panel(data, key, 271*k+10, title, cap)
    text(33, 592, 'Vertical axis shows RMS drift at the higher weight minus RMS drift at the lower weight, multiplied by 10⁶.', 17, 400, MUTED)
    text(33, 617, 'Scales differ across panels. A single deletion can reverse both channels. Thickness drift fell in every case.', 17, 400, MUTED)
    print('</g></svg>')


if __name__ == '__main__':
    main()
