"""Draw registered changes between published endpoint histories."""
from collections import Counter
from math import sqrt
from pathlib import Path

import reference as ref
from common_loss import history

HERE = Path(__file__).resolve().parent
COLORS = ("#ae4b24", "#d9e2e3", "#08796c")
LABELS = ("Decrease", "No change", "Increase")


def maps():
    first, last = (history(j) for j in (0, 16))
    assert first[1] == last[1]
    responses = [[], [], []]
    for i, (x, y) in enumerate(ref.POINTS):
        a, b = (row[i] for row in first[0])
        c, d = (row[i] for row in last[0])
        def rough(z):
            return ref.surface(x, y, float(z))[3]
        assert c-a == d-b
        responses[0].append(c-a)
        responses[1].append((d-c)-(b-a))
        responses[2].append((rough(d)-rough(c))-(rough(b)-rough(a)))
    measurements = (HERE/"common_loss.txt").read_text().splitlines()
    gap, = [float(line.split()[3]) for line in measurements if line.startswith("gap analytic rough ")]
    assert abs(sqrt(sum(x*x for x in responses[2])/221)-gap) < 1e-12
    return responses


def draw():
    print('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="510" viewBox="0 0 1200 510">')
    print('<title>What changes when the same amount of drying moves left?</title>')
    print('<desc>From the first to the last history, both films lose depth on the left and gain it on the right. The stamp adds the same depth in both histories. Its roughness effect falls at 24 sites and rises at 19.</desc>')
    print('<rect width="1200" height="510" fill="#f8faf9" rx="12"/>')
    print('<g font-family="Arial, sans-serif" fill="#142e37">')
    def label(x, y, value, size=18, bold=False, anchor="start"):
        weight = "bold" if bold else "normal"
        print(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}">{value}</text>')
    label(34, 43, "What changes when the same amount of drying moves left?", 28, True)
    label(35, 76, "Each square is one site. The outline marks the stamp. Colour shows direction only.", 19)
    titles = ("Depth in either branch", "Depth added by the stamp", "Roughness added by the stamp")
    summaries = ("63 decrease   ·   56 increase", "All 221 unchanged", "24 decrease   ·   19 increase")
    panels = zip((214, 600, 986), titles, summaries, maps(), strict=True)
    for index, (cx, title, summary, changes) in enumerate(panels):
        label(cx, 127, title, 21, True, "middle")
        counts = Counter()
        outline = []
        for (x, y), value in zip(ref.POINTS, changes, strict=True):
            i = 0 if value < -1e-12 else 2 if value > 1e-12 else 1
            counts[i] += 1
            u, v = cx+18*x-9, 273-18*y-9
            print(f'<rect x="{u+1}" y="{v+1}" width="16" height="16" rx="1" fill="{COLORS[i]}"/>')
            if ref.inside(x, y):
                for dx, dy, a, b, step in ((-1, 0, 0, 0, "v18"), (1, 0, 18, 0, "v18"),
                                            (0, 1, 0, 0, "h18"), (0, -1, 0, 18, "h18")):
                    if not ref.inside(x+dx, y+dy):
                        outline.append(f"M{u+a} {v+b}{step}")
        assert tuple(counts[i] for i in range(3)) == ((63, 102, 56), (0, 221, 0), (24, 178, 19))[index]
        path = "".join(outline)
        print(f'<path d="{path}" fill="none" stroke="#142e37" stroke-width="2.4" stroke-linecap="round"/>')
        label(cx, 424, summary, 20, False, "middle")
    for u, color, name in zip((365, 537, 724), COLORS, LABELS, strict=True):
        print(f'<rect x="{u}" y="463" width="17" height="17" rx="2" fill="{color}"/>')
        label(u+25, 478, name)
    print('</g></svg>')


if __name__ == "__main__":
    draw()
