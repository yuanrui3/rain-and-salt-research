"""Generate the predeclared paired decision and six strata."""
from coherence_figure import HERE
from coherence_table import parse,verdict,summary


def report(rows):
    primary,secondary = verdict(rows)
    values,labels = rows['analytic',(0,0),'plane']
    decision = 'passed' if primary else 'failed'
    other = 'passed' if secondary else 'failed'
    names = ['Centre','Site weights D','Within-block products B','Across-block products C',
             'Same block D + B','Full D + B + C','Site sign SD','Block sign SD']
    detail = ['| Component | Value × 1,000,000 |','|---|---:|']
    detail.extend(f'| {name} | {v*1e6:.9g} |' for name,v in zip(names,values,strict=True))
    tab = ['| Material | Lights | Win to loss | Loss to win | D recovers | D + B recovers | Tie | Unchanged | Rule differences |',
           '|---|---|---:|---:|---:|---:|---:|---:|---:|']
    tab.extend('| '+' | '.join(map(str,r))+' |' for r in summary(rows))
    return f"""# When averaging changes the winner

At the original corner, the [test of cross-site products](CoherencePlan.md) **{decision}**. The separate test of cross-block products **{other}**. Both refer to the eight-second analytic stamp under the in-plane lights.

Each comparison subtracts Chart's mean squared error from Linear's. A negative difference favours Linear. We compare the error in how much the stamp changes the light at a fixed site. The centre uses one sample. The other three controls use the same 5 mm footprint. They include only individual squared errors, then also products within a texture block, then all products.

![The original corner and fifteen other placements across the four controls](coherence.svg)

## The original corner

""" + '\n'.join(detail) + f"""

The four decisions for Linear were **{labels[0]}**, **{labels[1]}**, **{labels[2]}** and **{labels[3]}** in figure order. D is the expected difference after giving each site's error vector an independent fair sign. D + B uses one sign per block. Both methods and all lamps at a given site get the same sign. The last two rows give standard deviations over these hypothetical signs. They do not measure uncertainty over surfaces.

## All placements

Each row covers sixteen placements of one surface. Win and loss refer to Linear at the centre and with all products. Among strict reversals, the two recovery counts ask how often a control restores the centre decision. A tie means at least one endpoint tied under the mean square rule. Unchanged counts only matching strict outcomes. The last column counts discrepancies with the original RMS rule over both endpoints, out of 32.

""" + '\n'.join(tab) + """

The [archive](coherence.txt) gives material, x and y offset, lights, the eight unscaled values in table order, the four mean square decisions and the original centre and footprint RMS decisions. We checked all 384 original RMS errors, the independent texture reader and direct sums of sample products. The controls delete terms from a squared error calculation. They do not identify a causal step in the encoder or establish whether a viewer can see the differences.

Run `python -B hodge/coherence_score.py` and `python -B hodge/test_coherence_report.py`.
"""


if __name__=='__main__':
    print(report(parse((HERE/'coherence.txt').read_text().splitlines())),end='')
