"""Draw signs from the reported comparisons with a separate column for pooled RMS."""
from itertools import groupby
from pathlib import Path

FIELDS = (("ice", "Thickness"), ("byte_rough", "Roughness · 8-bit"),
          ("byte_normal", "Normal · 8-bit"), ("continuous_rough", "Roughness · continuous"),
          ("continuous_normal", "Normal · continuous"))
COLORS = {"positive": "#be5127", "negative": "#08756b", "zero": "#d1dadb", "small": "#d1dadb"}


def draw(lines):
    rows = [line.split() for line in lines]
    print('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="505" viewBox="0 0 1200 505">')
    print('<title>How the number of storms averaged affects the direction of drift</title>')
    print('<desc>Each strip compares the two fits at each of 164 tail sizes. The final column shows the direction under pooled RMS.</desc>')
    print('<rect width="1200" height="505" rx="12" fill="#f8faf9"/>')
    print('<g font-family="Arial, sans-serif" fill="#162e36">')
    def label(x, y, value, size=19, bold=False, anchor="start"):
        weight = "bold" if bold else "normal"
        print(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}">{value}</text>')
    def block(x, y, width, height, key):
        print(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{COLORS[key]}"/>')
    label(32, 43, "Does more interaction weight make the prediction steadier?", 28, True)
    label(33, 78, "For each fit, average its k largest storm drifts. Compare those averages at the same k.", 20)
    label(297, 132, "Number of storms averaged (k)", 18, True)
    label(1121, 132, "Pooled RMS", 17, True, "middle")
    for k in (1, 20, 40, 60, 80, 100, 120, 140, 164):
        label(299+4.5*(k-1), 162, str(k), 17, False, "middle")
    for i, (name, text) in enumerate(FIELDS):
        y = 177+48*i
        label(32, y+23, text, 20)
        signs = [r[-1] for r in rows if r[:2] == ["tail", name]]
        assert [int(r[2]) for r in rows if r[:2] == ["tail", name]] == list(range(1, 165))
        pos = 297
        for key, group in groupby(signs):
            width = len(list(group))*4.5
            block(pos, y, width, 32, key)
            pos += width
        assert pos == 1035
        pooled, = [r[3] for r in rows if r[:2] == ["channel", name]]
        block(1090, y, 62, 32, pooled)
    for x, key, text in ((297, "negative", "Less drift"), (492, "positive", "More drift"),
                         (692, "zero", "Within tolerance")):
        block(x, 439, 18, 18, key)
        label(x+27, 455, text, 18)
    label(33, 487, "Colours show direction only. Each fit can have different storms in its worst k.", 17)
    print("</g></svg>")


if __name__ == "__main__":
    draw(Path(__file__).with_name("tail_scores.txt").read_text().splitlines())
