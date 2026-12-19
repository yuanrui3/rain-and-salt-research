"""Regenerate the support diagram directly from the integer reference."""
import reference as ref

colors = ('#12665d', '#c45515', '#dce3e3')
print('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="408" viewBox="0 0 1080 408">')
print('<title>Film remaining at the same 221 sites under two actions</title>')
print('<rect width="1080" height="408" rx="12" fill="#f8faf9"/>')
print('<g font-family="Arial, sans-serif" fill="#172e36">')
print('<text x="37" y="43" font-size="26" font-weight="bold">Where does film remain after the wash?</text>')
for x, color, label in zip((38, 290, 567), colors, ('Both branches', 'Stamped branch only', 'Both clear'), strict=True):
    print(f'<rect x="{x}" y="67" width="15" height="15" rx="2" fill="{color}"/>')
    print(f'<text x="{x+24}" y="81" font-size="18">{label}</text>')
for j, t in enumerate((8, 10, 12, 14)):
    cx = 150+260*j
    print(f'<text x="{cx}" y="130" font-size="21" text-anchor="middle" font-weight="bold">{t} s</text>')
    groups = [[], [], []]
    for x, y in ref.POINTS:
        off, on = [ref.thickness(x, y, t, c) for c in (False, True)]
        assert 0 <= off <= on
        index = 0 if off else 1 if on else 2
        groups[index].append(f'M{cx+13*x-5} {232-13*y-5}h10v10h-10Z')
    assert sum(map(len, groups)) == 221
    for group, color in zip(groups, colors, strict=True):
        if group:
            print(f'<path fill="{color}" d="{" ".join(group)}"/>')
    for g, label, y in ((0,'shared',353), (1,'stamp only',380)):
        print(f'<text x="{cx}" y="{y}" text-anchor="middle" font-size="18" fill="{colors[g]}">{len(groups[g])} {label}</text>')
print('</g></svg>')
