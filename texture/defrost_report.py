"""Reconstruct the decision from exported method losses, using decimal fractions."""
from fractions import Fraction as Q
from pathlib import Path

LAMPS = ['Z']+[str(theta)+side for theta in (45,75) for side in ('+X','+Y','-X','-Y')]
EPS = Q(1,10**12)


def report(text,archive):
    source = iter(text.splitlines())
    assert next(source)==('x y lamp full compact signed_full signed_compact neg_full neg_compact neg_ref '
                          'near_full near_compact near_ref')
    groups = {l:[] for l in LAMPS}
    references = {}
    for y in range(4):
        for x in range(4):
            for l in LAMPS:
                row = next(source).split()
                assert len(row)==13 and row[:3]==[str(x),str(y),l]
                a,b,c,d = map(Q,row[3:7])
                counts = tuple(map(int,row[7:]))
                assert min(a,b,c,d)>=0 and min(counts)>=0 and max(counts)<=8*512*64*4
                if l=='Z':
                    assert counts[:3]==(0,0,0) and a==c and b==d
                assert references.setdefault(l,counts[2::3])==counts[2::3]
                if not any(counts[:3]):
                    assert a==c and b==d
                groups[l].append((b-a,d-c,x,y,counts))
    assert not list(source)
    # Check the signed projection sum using only the two serialized tables.
    normals = {}
    for line in archive.splitlines():
        f = line.split()
        if len(f)==15 and f[2]=='mean' and f[0]!='all':
            pos = (int(f[0]),int(f[1]))
            assert pos not in normals
            normals[pos] = Q(f[7])
    assert len(normals)==16
    for j,(_,z,x,y,_) in enumerate(groups['Z']):
        trace = sum(groups[l][j][1] for l in LAMPS[1:5])-z
        assert abs(trace-normals[x,y])<=EPS
    worst = max(r[0] for rows in groups.values() for r in rows)
    places = [f'{l} ({x}, {y})' for l,rows in groups.items() for gap,_,x,y,_ in rows if gap==worst]
    answer = 'Yes' if worst< -EPS else 'No'
    lines = ['# Defrost under nine diffuse lamps','',
             f'**Does compact win all 144 comparisons? {answer}.** '
             f'The largest compact minus full difference was {float(worst):+.10e} at '+', '.join(places)+'.','',
             'The [protocol](DefrostLightPlan.md) reuses synthetic training nights and varies a single lamp. '
             'Each row counts origins at which the compact method had lower, tied or higher squared error '
             'in the change from parking to idling with automatic defrost. Signed counts omit the clamp.','',
             '| Lamp | Lower | Tied | Higher | Signed lower | Signed tied | Signed higher |',
             '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    for l,rows in groups.items():
        out = []
        for j in (0,1):
            low = sum(r[j]<-EPS for r in rows)
            high = sum(r[j]>EPS for r in rows)
            out.extend([low,16-low-high,high])
        lines.append('| '+l+' | '+' | '.join(map(str,out))+' |')
    totals = [sum(r[-1][j] for rows in groups.values() for r in rows) for j in range(6)]
    lines += ['', 'Across lamps and origins, counts for full, compact and reference were '
              +', '.join(map(str,totals[:3]))+' below zero and '+', '.join(map(str,totals[3:]))
              +' within 10⁻¹² of zero. These counts can overlap. Each method contributes '
              '150,994,944 endpoint projections, including repeats across origins.','',
              'The [table](defrost_light.txt) includes both sets of losses. These unit diffuse responses '
              'do not measure rendered image quality or generalization to new storms.']
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    print(report(Path(__file__).with_name('defrost_light.txt').read_text(),
                 Path(__file__).with_name('aligned.txt').read_text()),end='')
