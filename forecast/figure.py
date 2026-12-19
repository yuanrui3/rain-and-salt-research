"""Figure for the five-bit comparison. Rebuild from the two-second report."""
from pathlib import Path
from xml.sax.saxutils import escape

records = {line.split()[1]: line.split()[2:] for line in
           Path(__file__).with_name('results.txt').read_text().splitlines() if line.startswith('2 ')}
print('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="356" viewBox="0 0 1080 356">')
print('<title>Five-bit frost forecasts on 512 synthetic training nights</title>')
print('<rect width="1080" height="356" fill="#f5f8f6" rx="14"/>')
print('<g font-family="Arial, sans-serif" fill="#16373b">')


def label(x, y, words, size=18, weight='normal'):
    print(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}">{escape(words)}</text>')


label(32, 42, 'Which five bits should the forecast keep?', 28, 'bold')
label(32, 74, '512 synthetic nights · Each pair was excluded from its own fit · Two-second simulation', 18)
label(32, 124, 'Stored information', 19, 'bold')
label(325, 124, 'Pairs with identical codes', 19, 'bold')
label(698, 124, 'Defrost response error', 19, 'bold')
for i, (key, name, color) in enumerate([
        ('uniform5', '5 uniform frost bits', '#50758b'),
        ('adaptive5', '5 adaptive frost bits', '#bd641f'),
        ('ordered5', '4 frost bits + 1 order bit', '#117468')]):
    y = 148 + i*52
    label(32, y+20, name, 19)
    count, _, error = map(float, records[key][:3])
    for x, v, maximum, caption in [(325, count, 300, str(int(count))),
                                    (698, error, .35, f'{error:.4f}')]:
        width = 264*v/maximum
        assert 0 <= width <= 264
        print(f'<rect x="{x}" y="{y}" width="264" height="26" fill="#e1e9e6" rx="3"/>')
        print(f'<rect x="{x}" y="{y}" width="{width:.3f}" height="26" fill="{color}" rx="3"/>')
        label(x+275, y+20, caption, 18, 'bold')
label(32, 327, 'Lower is better. Left scale 0–300 pairs. Right scale 0–0.35 mean absolute error in the frost response.', 17)
print('</g></svg>')
