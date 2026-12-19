"""Plot the two different assignment tables from the checked branch counts."""
from pathlib import Path


def box(x, y, w, h, fill):
    print(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')


def text(x, y, message, size=18, weight=400, anchor='start', color='#16333a'):
    print(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
          f'text-anchor="{anchor}" fill="{color}">{message}</text>')


def main():
    lines = (Path(__file__).parent/'assignment.txt').read_text().splitlines()
    tables = {}
    for key in ('fold', 'coordinates'):
        rows = [line.split() for line in lines if line.startswith(key+' ')]
        if [int(r[1]) for r in rows] != list(range(4)):
            raise ValueError(key)
        tables[key] = [[int(v) for v in r[3:7]] for r in rows]
    if tables['fold'] != [[32]*4]*4 or tables['coordinates'] != [
            [128*int(i == j) for j in range(4)] for i in range(4)]:
        raise ValueError('Recheck caption and counts')
    print('<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="485" viewBox="0 0 1060 485">')
    print('<title>Balanced nights, fixed sampling positions</title>')
    print('<desc>Each forecast fold includes 32 excluded nights per phase. Each phase '
          'uses a single set of 64 sampling positions across all 128 of its nights.</desc>')
    box(0, 0, 1060, 485, '#f6f9f7')
    print('<g font-family="Arial, Helvetica, sans-serif">')
    text(36, 46, 'Each fold spans four phases. Each phase uses one grid.', 29, 700)
    text(36, 80, 'Both tables count the same 512 nights once. Columns identify the surface phase seed.',
         19, color='#45626a')
    for offset, key, title, label in [(36, 'fold', 'Nights excluded from each fit', 'Fold'),
                                      (555, 'coordinates', 'Nights at each sampling grid', 'Grid')]:
        text(offset, 133, title, 21, 700)
        for j in range(4):
            text(offset+130+96*j, 171, 100+j, 17, 600, 'middle')
        for i, row in enumerate(tables[key]):
            y = 184+53*i
            text(offset, y+31, f'{label} {i}', 18)
            for j, n in enumerate(row):
                x = offset+84+96*j
                box(x, y, 92, 49, {0:'#e8eeed', 32:'#a9d7cf', 128:'#12675f'}[n])
                text(x+46, y+31, n, 19, 600, 'middle',
                     '#ffffff' if n == 128 else '#16333a' if n else '#627777')
    text(36, 434, 'Omitting a phase also removes its grid and its nights. Their effects cannot be separated here.', 19)
    text(36, 464, 'Each grid has 64 sites. Both material fits used the same separate calibration seeds, 0–15.',
         17, color='#45626a')
    print('</g></svg>')


if __name__ == '__main__':
    main()
