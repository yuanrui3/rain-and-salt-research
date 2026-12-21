"""Summarize every light group and both predeclared baselines."""
from refine_table import HERE,parse,summary,verdict,METHODS,MATERIALS,ORIGINS


def report(lines):
    values,ranks = parse(lines)
    decision = 'passed' if verdict(ranks) else 'failed'
    details = []
    for m in METHODS:
        n,*errors = values['analytic',(0,0),m]
        details.append(f'| {m} | {n} | '+' | '.join(f'{v*1000:.7g}' for v in errors)+' |')
    rows = list(summary(ranks))
    captions = []
    for control in METHODS[:2]:
        selected = [r for r in rows if r[1]==control]
        wins = sum(r[6] for r in selected)
        trades = sum(r[9] for r in selected)
        captions.append(f'Against {control}, Area won {wins} of 96 footprint comparisons. In {trades} of those wins the centre error increased.')
    table = ['| '+' | '.join(map(str,row))+' |' for row in rows]
    return f"""# Can a normal-only objective improve lighting?

**The [primary test](RefinePlan.md) {decision}.** It required Area to beat both controls at 5 mm under each of two light groups on the analytic stamp at the original corner. No lighting information entered the encoder. All three streams used 672 bytes and the same reader.

{' '.join(captions)} These are related measurements on three versions of one stamp at eight seconds. No placement was selected for deployment.

![Change in error at the centre and over a footprint](refine.svg)

## Original analytic placement

Original uses the original palette indices. Site changes only the signed half-difference indices, minimizing a weighted sum of individual normal errors in the stamp response. Area also accounts for products between neighbouring errors. Each takes one pass over the same 442 scalar indices. The first column of numbers counts changes. All remaining columns show RMS errors multiplied by 1,000.

| Method | Changed | Endpoint normal | Point response normal | 5 mm response normal | Centre plane | Centre outside | 5 mm plane | 5 mm outside |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
""" + '\n'.join(details) + """

Point and endpoint normal errors use 221 sites. The averaged normal response and all lighting errors use 165 centres. For lighting, each texel is shaded before averaging. The three normal columns and the four lighting columns have different units.

## All placements

Each row compares Area with one control at 16 placements. W, T and L denote a smaller error, a tie within 1e−12 and a larger error in unscaled units. Trade counts a win at 5 mm accompanied by a loss at the centre.

| Material | Control | Lights | Centre W | T | L | 5 mm W | T | L | Trade |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
""" + '\n'.join(table) + """

The [archive](refine.txt) preserves raw measurements and paired decisions. We reproduced the 192 original lighting scores, checked the second decoder and verified that no bytes outside the permitted selector bits changed. This test does not measure encoding speed, hardware interpolation or perceived detail. It does not alter the earlier comparison with Chart.

Run `python -B hodge/refine_score.py` and `python -B hodge/test_refine_report.py`.
"""


if __name__=='__main__':
    print(report((HERE/'refine.txt').read_text().splitlines()),end='')
