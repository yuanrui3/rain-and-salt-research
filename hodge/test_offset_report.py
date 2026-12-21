"""Check the reported numbers and coordinates without running the SVG writer."""
from collections import Counter
from decimal import Decimal as D, localcontext
from pathlib import Path
from xml.etree import ElementTree
from offsets import fields


HERE = Path(__file__).resolve().parent


def check(figure, article, profile, table):
    a,b = fields()
    root = ElementTree.fromstring(figure)
    lines = root.findall('.//{*}polyline')
    assert len(lines) == 2
    for line,h in zip(lines,(b,a)):
        assert line.get('points').split() == [f'{125+i*24},{221-x*30}' for i,x in enumerate(h)]
    bars = root.findall('.//{*}rect')[1:]
    assert len(bars) == 62
    readings = {}
    for row,h in enumerate((a,b)):
        values = []
        for i in range(31):
            t = h[i+1]-h[i]
            light = D(16-3*t)/(5*D(16+t*t).sqrt())
            v = round(255*light)
            bar = bars[row*31+i]
            assert bar.get('fill') == f'rgb({v},{v},{v})'
            assert int(bar.get('x')) == 125+i*24 and int(bar.get('y')) == 298+row*38
            values.append(v)
        readings[row] = values
    assert Counter(readings[0]) == Counter(readings[1])
    marks = [int(c.get('cx')) for c in root.findall('.//{*}circle')]
    changed = [i for i in range(31) if readings[0][i] != readings[1][i]]
    assert len(changed) == 16 and marks == [137+i*24 for i in changed]
    assert '16 of 31 intervals' in article and '496 sample pairs' in article
    rows = [line.split('|') for line in article.splitlines() if '| Yes |' in line]
    data = [line.split() for line in table.splitlines()[3:]]
    assert len(rows) == len(data) == 3
    for row,(_,same,rms,bound,risk) in zip(rows,data):
        assert same == '1' and risk == bound
        assert [r.strip() for r in row[3:5]] == [f'{D(v):.6f}' for v in (rms,bound)]
    assert '70.35' in profile and 'over 35 times' in profile
    assert 'n²R² / B ≤ E ≤ 3n²R² / 2' in profile
    assert 'B = 2p(2p+1)/(3n)' in profile


def sums():
    lines = (HERE/'profile.txt').read_text().splitlines()[1:]
    assert len(lines)==4
    for row,n in zip(lines,(4,8,16,4950)):
        # On even lines the centred sign weights rise by one and then fall by one.
        w = sum(min(i,n-i)**2 for i in range(1,n))
        # Two interior spikes one unit high give squared differences 1, 4, 1.
        lo = D(n)/D((n-1)*w).sqrt()
        hi = D(n)/2 * (D(6)/(n-1)).sqrt()
        ratio = D(n-1).sqrt()
        assert row.split() == [str(n)] + [f'{x:.8f}' for x in (lo,2/ratio,D(2),hi,ratio)]
    assert f'{ratio:.2f}' == '70.35' and ratio/2 > 35


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with localcontext() as ctx:
        ctx.prec = 48
        sums()
        parent = HERE.parent
        main = parent/'PAPER.md'
        extra = parent/'SUPPLEMENT.md'
        if not main.exists():
            main,extra = parent/'Manuscript.md',parent/'Supplement.md'
        for p,token in ((main,'alters the normal on 16 of 31 intervals'),
                        (extra,'a factor of 70.35 in RMS slope'),
                        (extra,'Their normals differ on 16 of 31 intervals')):
            paragraph, = [s for s in p.read_text(encoding='utf8').splitlines()
                          if '(hodge/Offsets.md)' in s]
            assert token in paragraph
        args = [(HERE/name).read_text(encoding='utf8') for name in
                ('offsets.svg','Offsets.md','Profile.md','offsets.txt')]
        check(*args)
        for i,token in [(0,'cx="161"'),(0,'125,191'),(0,'204,204,204'),(1,'16 of 31'),
                        (1,'0.264385'),(2,'70.35'),(2,'3n²R²'),(3,'0.189568891')]:
            bad = args.copy()
            assert token in bad[i]
            bad[i] = bad[i].replace(token,token.replace('1','2') if '1' in token else '0')
            try:
                check(*bad)
            except AssertionError:
                continue
            raise AssertionError('unchecked statement '+token)
    print('PASS profile bounds, response table, 64 heights, 62 light samples, 16 marked intervals and eight mutations')
