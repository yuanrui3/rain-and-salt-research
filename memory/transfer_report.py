"""Audit all reported tables on common denominators before rendering."""
from fractions import Fraction as F
from pathlib import Path
from transfer import RULES

HERE = Path(__file__).resolve().parent
CHANNELS = ('frost','rough','normal')


def parse(lines):
    assert len(lines)==5*len(RULES)+1
    paths,rows,joint = {},{},{}
    for f in range(4):
        for i,n in enumerate(RULES):
            tag,k,name,cuts,*data = lines[f*len(RULES)+i].split()
            assert (tag,int(k),name)==('fold',f,n)
            path = tuple(map(int,cuts.split(',')))
            assert path==tuple(sorted(set(path))) and 1<=path[0]<=path[-1]<=65536
            assert len(path)<=31
            paths[f,n] = path
            row = tuple(map(F,data))
            assert len(row)==6 and all(0<=x<=4 for x in row)
            rows[f,n] = row
            for other in RULES:
                if (f,other) in paths and path==paths[f,other]:
                    assert row==rows[f,other]
    for i,n in enumerate(RULES):
        tag,name,*data = lines[4*len(RULES)+i].split()
        assert (tag,name)==('joint',n)
        actual = tuple(map(F,data))
        means = tuple(sum(rows[f,n][j] for f in range(4))/4 for j in range(6))
        assert actual==means+tuple((means[j]+means[3+j])/2 for j in range(3))
        joint[n] = actual
    # Each fold must independently attain the lexicographic optimum
    # among the archived witnesses, including any exact ties.
    for f in range(4):
        for n,terms in RULES.items():
            if terms:
                def key(other):
                    r = rows[f,other]
                    return tuple(s*(r[i]+r[3+i]) for i,s in terms),paths[f,other]
                assert key(n)==min(map(key,RULES))
    tag,a,b,decision = lines[-1].split()
    gaps = tuple(joint['frost_then_'+n+'_min'][i+6]-joint[n+'_min'][i+6]
                 for i,n in ((1,'rough'),(2,'normal')))
    assert tag=='gap' and gaps==(F(a),F(b)) and min(gaps)>=0
    assert decision==('pass' if min(gaps)>F(1,10**12) else 'fail')
    return paths,rows,joint,gaps,decision


def report(result):
    paths,rows,joint,gaps,decision = result
    table = []
    for name,values in joint.items():
        label = name.replace('_',' ').replace('rough ','roughness ')
        table.append('| '+label+' | '+' | '.join(f'{float(x):.10g}' for x in values)+' |')
    status = 'passed' if decision=='pass' else 'failed'
    return f"""# Does the best frost forecast also minimize shading error?

**The [joint test](TransferPlan.md) {status}.** Among all placements minimizing the pooled frost error, the smallest achievable roughness error exceeded its own minimum by {float(gaps[0]):.10g}. The corresponding excess for the change in normal was {float(gaps[1]):.10g}. The test requires both excesses to be greater than 1e−12. A zero excess means the two objectives can share a minimizer.

The experiment holds all fitting inputs and model coefficients fixed. A cut can move between consecutive occupied fitting readings without changing a single fitting rank. An excluded reading in that gap can switch ranks. Each placement uses one table per fold for both numerical steps. A different table may minimize each column.

## Error in the response to automatic defrost

The two fixed placement rules use the upper end or the lower integer midpoint of each gap. All other rows use the excluded outcomes to measure sensitivity. They cannot be used as estimates of accuracy for a learned placement rule. Min and max refer to the pooled value. The last four rows first minimize frost error and break exact ties using the indicated shading quantity.

| Placement | 2 s frost | 2 s roughness | 2 s normal | 10 s frost | 10 s roughness | 10 s normal | Pooled frost | Pooled roughness | Pooled normal |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
""" + '\n'.join(table) + """

Each step averages 1,024 histories from four folds of 512 previously inspected synthetic nights. Predictions use the difference between idling with automatic defrost and remaining parked. Shading errors compare the frozen neural material on predicted endpoints to the analytic material on simulation endpoints at 64 registered sites. Normal error uses Euclidean distance between changes of unit normals. These errors include material mismatch.

## Why the search is exact for the computed losses

A reading can change rank at only one cut. Within a gap, moving past an excluded tick changes the loss by the sum of the affected observations' increments. Every observation belongs to at most one such sum. Minimizing a sum over disjoint gaps therefore reduces to choosing a minimum separately in each gap. The same argument applies to the secondary criterion restricted to ties. Exact sums preserve ties in the computed binary64 observation losses. They give no guarantee about floating point differences on other systems.

The [archive](transfer.txt) lists all integer cut vectors and exact fractions. Separate replays check the fitting ranks, placement rules, fixed collision counts and each witness's response scores. The [earlier collision bound](SlackResults.md) applies even when forecasts of separated histories are inaccurate. This experiment uses code ranks and cannot establish performance of a decoder that recomputes physical bin midpoints as thresholds move.

Run `python -B memory/transfer_score.py` and `python -B memory/test_transfer_report.py`.
"""


if __name__=='__main__':
    print(report(parse((HERE/'transfer.txt').read_text().splitlines())),end='')
