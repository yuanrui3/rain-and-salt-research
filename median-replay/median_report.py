"""Show median plus each control for every branch with no post-hoc filtering."""
from math import sqrt
from median_loss import CHANNELS,CONTROLS

NAMES = {'Median':'Median heat','Midpoint':'Equal blend',4:'Four bits',
         'One heat':'Fine heat','Free':'Free'}


def report(results,ambiguous):
    lines = ['# One restored heat on the sampled display partition','']
    if ambiguous is not None:
        assert results is None
        temp,i,seconds,l,h,left,right = ambiguous
        assert left<l<=(left+right)/2<=h<right
        lines += ['The [protocol](Plan.md) stopped at a switch enclosure containing a record midpoint.',
                  '',f'First unresolved midpoint at {temp} °C, record {i}, time {seconds} s. Indices start at zero.',
                  '',f'Record endpoints {left} and {right}, midpoint {(left+right)/2}.',
                  '',f'Enclosure [{l}, {h}]. No decisions.']
        return '\n'.join(lines)
    lines += ['The [protocol](Plan.md) restores one exact rational midpoint per saved interval. The partition has 2,218 records, 8,868 shared bytes and two bytes per saved cell. No representative table is required. The [controls](../return-risk/Results.md) reuse the same interval boundaries except Fine heat, which restores one heat from a finer partition of 30,723 records. Free is the uncapped mean with unit length retained for normals.',
              '', 'Each peak covers all initial heats. RMS averages squared error before taking the root. All pools three equally weighted forecasts.']
    for name,(reference,median,choices) in zip(CHANNELS,results,strict=True):
        lines += ['',f'## {name}','','| Air (°C) | Decoder | Peak | RMS |',
                  '| --- | --- | --- | --- |']
        for m in (2,3,4,'All'):
            tag = 'All' if m=='All' else str(-m)
            for k,label in NAMES.items():
                peak,mse = median[m] if k=='Median' else reference[m][k]
                lines.append(f'| {tag} | {label} | {peak:.12f} | {sqrt(mse):.12f} |')
        lines += ['','| Control | Median pooled RMS lower by more than 10⁻¹² |',
                  '| --- | --- |']
        for k in CONTROLS:
            assert choices[k] in ('yes','no','unresolved')
            lines.append(f'| {NAMES[k]} | {choices[k]} |')
    lines += ['','Decisions use unrounded values with cut enclosure uncertainty. The common optimum concerns in-record histories and additive symmetric losses under the stated model. This experiment does not establish a guarantee for later actions, reduced precision, other observation times or visual quality.']
    return '\n'.join(lines)
