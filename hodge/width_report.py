"""Width bands, calibrated decisions and exact equality archive."""
from width_table import HERE,parse,baseline,count,verdict,GROUPS


def describe(roots,pattern):
    if pattern=='0':
        return 'tied at every width'
    if not roots:
        return 'no ties'
    return ', '.join(f'{float((a+b)*5):.7f} mm (multiplicity {n})' for a,b,n in roots)


def report(rows):
    decisions = list(count(rows))
    wins,survived = (sum(r[j] for r in decisions) for j in (2,3))
    status = 'passed' if verdict(rows) else 'failed'
    details = []
    for g,label in zip(GROUPS,('In-plane','Off-plane'),strict=True):
        *_,ok,full,roots,pattern = rows['analytic',(0,0),g]
        details.append(f'* **{label} lights** {"passed" if ok else "failed"} the width test. '
                       f'Equality over 0 to 10 mm — {describe(roots,pattern)}.')
    table = ['| '+' | '.join(map(str,row))+' |' for row in decisions]
    return f"""# Does the 5 mm improvement survive a change of width?

**The [primary test](WidthPlan.md) {status}.** At the original analytic placement, Area had to give strictly lower mean squared lighting response error than Original at every width from 4 through 6 mm under both groups of lights. Each texture kept the same 672 bytes at every width.

Across the three materials and sixteen placements, {survived} of the {wins} [earlier wins](RefineResults.md) at 5 mm survived the entire interval. These are repeated measurements of one synthetic stamp. The range is a sensitivity test and has no camera calibration.

![Error ordering by square width for each light group, material and texture placement](width.svg)

## The original analytic placement

""" + '\n'.join(details) + """

Equality locations above are midpoints of certified intervals rounded to seven decimal places in millimetres. The decisions use the unrounded brackets and exact endpoint tests.

## All placements

Each row covers 16 placements. Retained counts prior wins that survived from 4 through 6 mm. The two interval columns count all strict wins on those closed intervals. The next two columns count differences between the earlier RMS tolerance and the exact signs. Roots counts cases with at least one isolated equality on 0 to 10 mm. Flat counts cases tied throughout.

| Material | Lights | Prior wins | Retained | 4–6 | 0–10 | Changed at 0 | Changed at 5 | Roots | Flat |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
""" + '\n'.join(table) + """

The [archive](width.txt) lists material, offset, lights, old and exact decisions at 0 and 5 mm, both interval decisions, open-interval signs, root brackets with multiplicities and polynomial coefficients in ascending order. Negative favours Area. The width variable is in units of 10 mm. Each bracket spans at most 10 / 2²⁴ mm. The certificates apply to the computed binary light values and centred bilinear averages. Neither hardware interpolation nor human perception was evaluated.

Run `python -B hodge/width_score.py` and `python -B hodge/test_width_report.py`.
"""


if __name__=='__main__':
    prior = baseline((HERE/'refine.txt').read_text().splitlines())[1]
    print(report(parse((HERE/'width.txt').read_text().splitlines(),prior)),end='')
