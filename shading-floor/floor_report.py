"""Per-forecast and pooled shading bounds with ordered witnesses."""
from extrema import TOL,decide


def table(headers,rows):
    def line(seq):
        assert len(seq)==len(headers)
        return '| '+' | '.join(map(str,seq))+' |'
    return '\n'.join([line(headers),line(['---']*len(headers)),*map(line,rows)])


def pair(value):
    a,b = map(int,value)
    return f'({a},{b})'


def render(outputs):
    summary = []
    low_witnesses = []
    high_witnesses = []
    sources = []
    for c,name in enumerate(('Normal chord','Roughness')):
        magnitudes = []
        for m in (2,3,4):
            half,lower,upper,status = outputs[m,c]
            values = (half[0],lower[0],upper[0])
            assert status==decide(*values)
            magnitudes.append(values)
            for kind,record in [('Half',half),('Reachable',lower)]:
                _,transition,k,a,b,center,n = record
                low_witnesses.append([name,-m,kind,transition,k*10,pair(a),pair(b),pair(center),n])
            _,segment,k,site,a,b = upper
            high_witnesses.append([name,-m,segment,k*10,site,pair(a),pair(b)])
        pooled = tuple(map(max,zip(*magnitudes,strict=True)))
        sources.append([name,*[-2-max(range(3),key=lambda j:magnitudes[j][k]) for k in range(3)]])
        for label,values in zip((-2,-3,-4,'All'),[*magnitudes,pooled],strict=True):
            status = decide(*values)
            gap = values[2]-values[1]
            shown = 0. if abs(gap)<=TOL else gap
            summary.append([name,label,*[f'{x:.12f}' for x in (*values,shown)],status])
    return '\n\n'.join([
        '# Bounds on registered shading errors',
        'The [protocol](Plan.md) compares three quantities on the same 32-bit grid. Half bounds even unrestricted predictions. Reachable requires a field obtainable at the observation being compared. Table uses one reconstructed heat for all three forecasts. Gap subtracts Reachable from Table.',
        table(['Channel','Air (°C)','Half','Reachable','Table','Gap','Decision'],summary),
        'All takes each maximum separately, then computes the gap. Agreement means the unrounded gap was within 10⁻¹² and is printed as zero. Unresolved means the comparison leaves room between the bounds.',
        'The following temperatures in °C identify the pooled witnesses in the tables below. Exact ties use the first temperature in the order −2, −3, −4 °C.',
        table(['Channel','Half','Reachable','Table'],sources),
        '## Lower bound witnesses',
        'Each row identifies the first maximizing transition at the specified temperature. A and B are canonical byte pairs on opposite sides, in order of increasing heat. Center minimizes the larger of its two errors over the available pairs. Count gives the number of candidates. The Half bound itself does not require a center.',
        table(['Channel','Air (°C)','Bound','Transition','Time (s)','A','B','Center','Count'],low_witnesses),
        '## Errors attained by the common table',
        table(['Channel','Air (°C)','Segment','Time (s)','Site','Reference','Decoded'],high_witnesses),
        'Indices start at zero. These numerical bounds concern this synthetic field and encoder grid. They do not establish what a player could see.'
    ])
