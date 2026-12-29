"""Draw the projected target grid at the two endpoint poses."""
from xml.etree import ElementTree as ET
from fractions import Fraction as F
from parallax import metrics, LIMIT


def figure():
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="350" viewBox="0 0 800 350" role="img" aria-labelledby="title desc">',
             '<title id="title">A quarter pixel reveals two more samples</title>',
             '<desc id="desc">The blue foreground covers four target centres at left and two at right. Exact visible area grows only from 4.75 to 5.25 square pixels.</desc>',
             '<rect width="800" height="350" fill="#fbfaf6"/>',
             '<g font-family="sans-serif" font-size="16" fill="#122c39">']
    def text(x, y, s, size=16):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}">{s}</text>')
    text(36, 36, 'The target stays fixed. The foreground edge moves left.', 23)
    for left, delta in ((36, F(0)), (436, LIMIT)):
        edge, count, a, b, area, _, _ = metrics(delta)
        width = int(80*(edge-10))
        assert F(width, 80) == edge-10
        text(left, 76, f'Camera shift {float(delta*1000):g} mm', 18)
        parts.append(f'<rect x="{left}" y="92" width="320" height="160" fill="#ffd690"/>')
        parts.append(f'<rect x="{left}" y="92" width="{width}" height="160" fill="#285879"/>')
        for i in range(5):
            parts.append(f'<path d="M{left+80*i} 92v160" stroke="#809191"/>')
        for i in range(3):
            parts.append(f'<path d="M{left} {92+80*i}h320" stroke="#809191"/>')
        visible = 0
        for i in range(4):
            x = 40+80*i
            ink = '#182d33' if x >= width else '#d3e4ee'
            visible += 2*(x >= width)
            for y in (132,212):
                parts.append(f'<circle cx="{left+x}" cy="{y}" r="5" fill="{ink}"/>')
        assert visible == count
        text(left, 280, f'{count} visible centres. Predictor {"A" if a < b else "B"} wins.')
        text(left, 305, f'{float(area):.2f} px² visible. Area favours A.')
    text(36, 335, 'Blue covers the ice. Dark dots mark visible samples. Each square represents one pixel.', 15)
    parts.append('</g></svg>')
    result = '\n'.join(parts)
    ET.fromstring(result)
    return result


if __name__ == '__main__':
    print(figure())
