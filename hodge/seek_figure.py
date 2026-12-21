"""Paired bar chart for the complete Direct archive, including zero changes."""
from seek_report import results


def draw(rows):
    names = {'Fixed': 'Fixed records', 'Four': 'Four modes', 'D1': 'DEFLATE × 1',
             'D3': 'DEFLATE × 3', 'D9': 'DEFLATE × 9'}
    assert [r[1] for r in rows] == list(names)
    img = ['<svg xmlns="http://www.w3.org/2000/svg" width="990" height="407" '
           'viewBox="0 0 990 407" role="img" aria-labelledby="title desc">',
           '<title id="title">Storage and single-visit reads for the Direct archive</title>',
           '<desc id="desc">DEFLATE with nine visits per group stores the least. '
           'Four modes fetches the fewest payload bytes per visit on average.</desc>',
           '<rect width="990" height="407" fill="white"/>']

    def text(x, y, value, size=16, heavy=False):
        img.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" '
                   f'font-weight="{700 if heavy else 400}" fill="#163545">{value}</text>')

    text(24, 37, 'A smaller archive can require a larger read', 26, True)
    text(24, 65, 'Direct slope changes across 54 visits, including 18 with no change. Lower is better in each column.')
    text(24, 109, 'Layout', 17, True)
    text(215, 109, 'Stored bytes including index', 17, True)
    text(605, 109, 'Mean bytes fetched per visit', 17, True)
    for i, (_, label, total, mean, _) in enumerate(rows):
        y = 131+44*i
        text(24, y+17, names[label])
        for x, magnitude, limit, caption, fill in (
                (215, total, 12000, f'{total:,}', '#136761'),
                (605, mean, 450, f'{float(mean):.2f}', '#486d9b')):
            length = round(280*magnitude/limit, 2)
            img.append(f'<rect x="{x}" y="{y}" width="{float(length):.2f}" height="22" fill="{fill}"/>')
            text(x+round(length)+10, y+17, caption, 15, True)
    text(24, 371, '× 1, × 3 and × 9 indicate visits per compressed group. One read fetches one whole group.')
    text(24, 394, 'The index stays in memory. Counts exclude the shared base surface and do not measure latency.', 15)
    return '\n'.join(img+['</svg>'])


if __name__ == '__main__':
    print(draw([row for row in results()[1] if row[0] == 'Direct']))
