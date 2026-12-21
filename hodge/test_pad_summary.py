"""Standalone paired report check without the observed inputs."""
from pad_table import ORIGINS,KEYS
from pad_report import report
from test_pad_report import check

for n in (0,1,4,12):
    lines,base = [],[]
    eligible = [o for o in ORIGINS if not set(o)<={0,3}]
    for x,y in ORIGINS:
        hit = (x,y) in eligible[:n]
        counts = '1 3 1' if hit else '0 0 0'
        lines += [f'change {x} {y} Linear {counts}',f'change {x} {y} Chart 0 0 0']
        for mm,g in KEYS:
            after = '3 2 1 loss' if hit else '1 2 -1 win'
            lines.append(f'contrast {x} {y} {mm} {g} 1 2 -1 win {after}')
            for i,mode in enumerate(('Linear','Chart'),1):
                base.append(f'light 8 analytic {mode} {x} {y} {mm} {g} 0 0 {i}')
    result = report(lines)
    check(lines,result,base)
    assert ('Both signs survived' in result)==bool(n)
    assert f'**{n} of 16 placements changed' in result
