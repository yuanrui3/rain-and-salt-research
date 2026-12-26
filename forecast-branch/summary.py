"""Report a feasible radius only with a construction, and impossibility only with a bound."""

LIMIT = 2**16-20289


def classify(lower,separate,common,limit=LIMIT):
    if not 1<=lower<=separate<=common:
        raise ValueError('Inconsistent bounds')
    if lower>limit:
        return 'impossible'
    if separate<=limit:
        return 'feasible'
    return 'unresolved'


def first(counts,limit=LIMIT):
    assert len(counts)==3 and counts[0]>=counts[1]>=counts[2]>=1
    return next((str(i) for i,count in enumerate(counts) if count<=limit),'none')


def table(headers,rows):
    def line(values):
        assert len(values)==len(headers)
        return '| '+' | '.join(map(str,values))+' |'
    return '\n'.join([line(headers),line(['---']*len(headers)),*map(line,rows)])


def report(details,joint,shared,singles,combined):
    assert len(details)==len(singles)==len(combined)==3
    sections = ['# Saving a pond before the forecast is known',
                'The [protocol](Plan.md) reserves 45,247 liquid codes. A mismatch counts once at a timestamp even if both material inputs differ. Each guarantee covers every initial heat in [0,1] and all three constant forecasts over 721 observations.']
    temps = ['−2','−3','−4']
    sections.append(table(['Air (°C)','Raw paths','Grouped paths','Raw cuts with multiple changes','Grouped cuts with multiple times','High precision checks'],
                          [[t,*row] for t,row in zip(temps,details,strict=True)]))
    sections.append(f'The joint path has {joint:,} classes. At {shared:,} cuts more than one forecast changes. The high precision column counts byte evaluations rechecked near a rounding boundary.')
    rows = []
    totals = []
    for r,(lower,separate,common) in enumerate(combined):
        if r==0:
            assert joint==lower==separate==common
        for t,info,branch in zip(temps,details,singles,strict=True):
            lo,hi = branch[r]
            assert 1<=lo<=hi<=separate and lo<=joint
            if r==0:
                assert info[1]==lo==hi
            rows.append([t,r,f'{lo:,}',f'{hi:,}'])
        informed = max(branch[r][1] for branch in singles)
        totals.append([r,f'{informed:,}',f'{lower:,}',f'{separate:,}',f'{common:,}',classify(lower,separate,common)])
    sections.extend(['## Saving with the forecast supplied in advance',
                     table(['Air (°C)','Radius','Packing bound','Reachable minimum'],rows),
                     '## How many liquid codes are required?',
                     'The informed encoder can reuse indices across forecasts. Its column takes the largest of the three reachable minima. All other columns use the same save regardless of the realized forecast. The packing bound applies even to arbitrary outputs. Separate and common columns are minima for their respective reachable decoders.',
                     table(['Radius','Informed','Shared packing bound','Separate heats','Common heat','Arbitrary output'],totals)])
    informed = first([max(branch[r][1] for branch in singles) for r in range(3)])
    separate,common = [first([row[k] for row in combined]) for k in (1,2)]
    sections.append(f'First tested radius that fits the informed encoder **{informed}**, separate heats **{separate}**, common heat **{common}**. “None” means no tested radius fits that construction.')
    sections.append('All counts describe synthetic material symbols. They exclude table storage, computation and visual sensitivity. A one-timestamp error can change the symbol by more than one byte level. The three forecasts do not cover weather changes during the event.')
    return '\n\n'.join(sections)
