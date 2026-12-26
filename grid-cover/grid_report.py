"""Report exact minima separately from impossible grid cells."""
from fractions import Fraction as Q


def certified_spacing(cuts):
    # Include first and last path widths even when the limiting grid points
    # would be available at either endpoint regardless of width.
    lower = [a for a,b in cuts]+[Q(1)]
    upper = [Q(0)]+[b for a,b in cuts]
    spacing = min(a-b for a,b in zip(lower,upper,strict=True))
    if spacing<=0:
        raise ArithmeticError('Cannot certify a positive separation')
    p = 1
    while Q(1,2**p-1)>=spacing:
        p += 1
    return spacing,p


def display(x):
    if x is None:
        return '—'
    return f'{x:,}' if isinstance(x,int) else x


def table(labels,rows):
    def row(cells):
        assert len(cells)==len(labels)
        return '| '+' | '.join(map(display,cells))+' |'
    return '\n'.join([row(labels),row(['---']*len(labels)),*map(row,rows)])


def report(values,spacing,sufficient,minima,budget):
    costs = []
    summary = []
    failed = []
    edge_counts = []
    for r,unrestricted in sorted(minima.items()):
        edge_values = set()
        for p,(edge,hit,absent,count,reason) in sorted(values[r].items()):
            edge_values.add(edge)
            if count is None:
                assert reason is not None
                failed.append([r,p,*reason])
                size = None
                verdict = 'Impossible cell'
            else:
                assert reason is None and count>=unrestricted
                size = ((2*count-1)*p+7)//8
                verdict = 'Fits' if count<=budget else 'Over budget'
                if count<=budget and r==2:
                    costs.append((size,p))
            summary.append([r,p,hit,absent,count,size,verdict])
        assert len(edge_values)==1
        edge = edge_values.pop()
        assert edge is not None and edge>=unrestricted
        edge_counts.append([r,unrestricted,edge,edge-unrestricted])
    if costs:
        size,p = min(costs)
        smallest = min(bits for _,bits in costs)
        conclusion = (f'At radius two the smallest tested precision that fits is {smallest} bits. '
                      f'The smallest passing packed table occupies {size:,} bytes at {p} bits per entry.')
    else:
        conclusion = 'At radius two none of the tested grids fit.'
    body = ['# Choosing the table directly on its storage grid',conclusion,
            f'The [protocol](Plan.md) allows {budget:,} liquid records. Each record restores one common heat under all three forecasts. A radius of two allows up to two changed timestamps out of 721 in each forecast for each initial heat.',
            'An impossible cell contains inputs that cannot share any available reconstruction. Adding records on that grid cannot fix the problem. An over-budget design is feasible with more records. Counts include the reachable singleton at zero if selected. Costs exclude the per-cell save, code and alignment.',
            table(['Radius','Bits','Aligned cuts','Unattainable paths','Minimum records','Bytes','Result'],summary),
            '## What is lost when a cut is unavailable?',
            'Without exact grid coincidences each adjacent pair of paths must share a record at the transition. The [edge cover](README.md) gives the minimum with this condition and otherwise unrestricted center paths. The difference column measures its additional cost over unrestricted common heat.',
            table(['Radius','Unrestricted','Edge cover','Difference'],edge_counts),
            f'Including domain endpoints, a certified lower bound on path width is {spacing} in initial heat units. The first p with 1/(2^p−1) strictly below this bound is {sufficient}. This is sufficient for every path to contain a grid point. If the grid also avoids all cuts, the edge and grid minima agree.']
    if failed:
        body += ['## First impossible cells',
                 'A and B are the earliest and latest paths in the cell. Center indices must lie between low and high inclusive. An inverted interval is empty. The last two columns give the largest attainable index below low and the smallest at or above low. A dash denotes absence. Indices start at zero.',
                 table(['Radius','Bits','Cell','A','B','Low','High','Below','At or above'],failed)]
    body.append('These are guarantees on synthetic material symbols. The optimization does not use shading magnitudes. It measures neither visibility nor runtime.')
    return '\n\n'.join(body)
