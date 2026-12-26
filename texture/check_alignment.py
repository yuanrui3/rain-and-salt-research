"""Read only exported differences and verify all pooled decisions by enumeration."""
from fractions import Fraction as F
from pathlib import Path

EPS = F(1,10**12)
ORIGINS = [(x,y) for y in range(4) for x in range(4)]
PHASES = list(range(72814,72822))
P = [F(0),F(3,10),F(1,2),F(1)]


def decide(d):
    return 1 if d>EPS else -1 if d< -EPS else 0


def score(row,p):
    return row[3]+(row[2]-row[3])*p


def region(rows,direction):
    cuts = {F(0),F(1)}
    for row in rows:
        r,c = row[2:4]
        if r!=c:
            for target in (-EPS,EPS):
                root = (target-c)/(r-c)
                if 0<root<1:
                    cuts.add(root)
    cuts = sorted(cuts)
    def accepted(p):
        return all(decide(score(row,p))==direction for row in rows)
    probes = [(a,a,accepted(a)) for a in cuts]
    probes += [(a,b,accepted((a+b)/2)) for a,b in zip(cuts,cuts[1:])]
    parts = [(a,b) for a,b,good in probes if good]
    if not parts:
        return 'empty'
    lo,hi = min(parts)[0],max(parts)[1]
    assert lo<hi
    for a,b,good in probes:
        middle = (a+b)/2
        expected = lo<middle<hi or (middle in (lo,hi) and accepted(middle))
        assert expected==good
    return ('[' if accepted(lo) else '(')+str(lo)+','+str(hi)+(']' if accepted(hi) else ')')


def check_mean(rows,m):
    for col,actual in zip(zip(*rows),m,strict=True):
        assert abs(sum(col)/len(rows)-actual)<=EPS
    for p in P:
        assert decide(score(m,p))==decide(sum(score(r,p) for r in rows)/len(rows))


def verify(text):
    lines = iter(text.splitlines())
    assert next(lines).split()==('column row tile dE dI rain cold equal common disk_full clip_full '
                                 'disk_offset clip_offset disk_raw clip_raw').split()
    def read(x,y,name):
        fields = next(lines).split()
        assert len(fields)==15 and fields[:3]==list(map(str,(x,y,name)))
        row = tuple(map(F,fields[3:9]))
        counts = tuple(map(int,fields[9:]))
        assert min(counts)>=0
        assert abs(2*row[4]-row[2]-row[3])<=2*EPS
        assert abs(row[4]-row[5]-row[1]/4)<=EPS
        return row,counts
    origins = []
    all_counts = []
    for x,y in ORIGINS:
        rows,counts = zip(*(read(x,y,t) for t in PHASES))
        m,c = read(x,y,'mean')
        assert c==tuple(map(sum,zip(*counts)))
        check_mean(rows,m)
        origins.append(m)
        all_counts.append(c)
    grand,total = read('all','all','mean')
    assert total==tuple(map(sum,zip(*all_counts)))
    check_mean(origins,grand)
    equal = [score(r,F(1,2)) for r in origins]
    worst = max(equal)
    places = [f'{x},{y}' for (x,y),v in zip(ORIGINS,equal) if v==worst]
    assert next(lines).split()==['worst',str(worst),*places]
    counts = {}
    for p in P:
        outcomes = [decide(score(r,p)) for r in origins]
        n = tuple(outcomes.count(d) for d in (-1,0,1))
        assert next(lines).split()==['counts',str(p),*map(str,n)]
        counts[p] = n
    regions = {}
    for name,direction in [('lower',-1),('higher',1)]:
        span = region(origins,direction)
        assert next(lines)==name+' '+span
        regions[name] = span
    assert not list(lines)
    assert (counts[F(1,2)][0]==16)==(worst< -EPS)
    return origins,grand,counts,regions,worst,places


def compact(span):
    if span=='empty':
        return span
    a,b = span[1:-1].split(',')
    return f'{span[0]}{float(F(a)):.8f}, {float(F(b)):.8f}{span[-1]}'


def report(text):
    origins,grand,counts,regions,worst,places = verify(text)
    yes = worst< -EPS
    headline = ('The compact encoding had lower pooled loss at every block origin.' if yes
                else 'The compact encoding did not have lower pooled loss at every block origin.')
    parts = ['# Is the defrost comparison stable across block origins?', '',
             '**'+headline+'** At equal weather weights the counts were %d lower, %d tied and %d higher.'%counts[F(1,2)],
             '', 'The [plan](AlignmentResponsePlan.md) keeps the same 64 sites on each of eight synthetic tiles and shifts the compression grid. '
             'All 512 training nights and both actions enter each origin. The only channel here is the shading normal at a two-second replay step. '
             'Loss is squared error in the change from parking to idling with automatic defrost. Differences subtract the full sixteen-map loss from the compact loss.',
             '', '## Pooled differences by local position','',
             'Each cell gives the equal-weight difference in millionths of a squared unit. Columns and rows are local texel coordinates in the compression block. '
             'The upper left reproduces the [original comparison](ResponseResults.md).','',
             '| Row / column | 0 | 1 | 2 | 3 |','| --- | ---: | ---: | ---: | ---: |']
    def display(v):
        return f'{float(v*1000000):+.6f}'
    for y in range(4):
        cells = [display(score(r,F(1,2))) for r in origins[4*y:4*y+4]]
        parts.append('| '+str(y)+' | '+' | '.join(cells)+' |')
    where = ', '.join('('+s+')' for s in places)
    parts += ['',f'The largest difference was {display(worst)} at {where}. The mean over origins was {display(grand[4])}. '
              'The primary decision uses the largest difference, with ties within 10⁻¹² of zero in the unscaled units.',
              '', '## Changing the weight of rain first','',
              '| Rain-first weight | Lower | Tied | Higher |','| --- | ---: | ---: | ---: |']
    for p,row in counts.items():
        parts.append('| %d%% | %d | %d | %d |'%(100*p,*row))
    parts += ['', 'The rain-first weights giving lower loss at all origins form the interval `'+compact(regions['lower'])+
              '`. For higher loss at all origins the interval is `'+compact(regions['higher'])+
              '`. Brackets include a boundary and parentheses exclude it. A boundary rounded to eight decimal places can conceal a narrow tie interval. '
              'The [detailed table](aligned.txt) gives exact fractions from the exported decimal differences, all tile differences and repair counts.',
              '', 'Origins reuse the same positions and histories. These results describe alignment sensitivity on the existing sample. '
              'They do not identify a preferred layout for unseen tiles, real weather frequencies or a visible improvement. '
              'The [earlier interaction decision](InteractionResults.md) remains unchanged.']
    return '\n'.join(parts)+'\n'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Assertions required')
    print(report(Path(__file__).with_name('aligned.txt').read_text()),end='')
