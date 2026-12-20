"""Independent text reader for all primary and sensitivity decisions."""
from math import fsum, isfinite
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
LABELS = ('anchored','offset','level','change')
PHASES = tuple(range(72814,72822))
EPS = 1e-12


def near(x,y):
    assert len(x)==len(y)
    assert all(isfinite(a) and abs(a-b)<=EPS for a,b in zip(x,y))


def average(rows):
    return tuple(mean(col) for col in zip(*rows,strict=True))


def parse(text, previous):
    rows = iter(text.splitlines())
    def fields(*prefix):
        row = next(rows).split()
        assert row[:len(prefix)]==list(map(str,prefix))
        return row[len(prefix):]
    assert next(rows)=='method used capacity'
    for name,used in zip(LABELS,(73800,73896,74096,74096)):
        assert fields(name,used,74096)==[]
    assert next(rows)=='tile level change different sampled_level sampled_change sampled_different'
    masks = {}
    for phase in PHASES:
        total = tuple(map(int,fields(phase)))
        assert len(total)==6
        a,b,c,d,e,f = total
        for n,x,y,z in ((1024,a,b,c),(64,d,e,f),(960,a-d,b-e,c-f)):
            assert 0<=x<=n and 0<=y<=n
            assert abs(x-y)<=z<=min(x+y,2*n-x-y) and (x+y-z)%2==0
        masks[phase] = d,e,f
    assert next(rows)=='step u v phase method normal_E I C roughness_E I C outside clipped'
    scores,fixes = {},{}
    offsets = [(2,x,y) for y in range(4) for x in range(4)]
    for case in [*offsets,(10,0,0)]:
        for phase in PHASES:
            for name in LABELS:
                vals = fields(*case,phase,name)
                assert len(vals)==8
                loss = tuple(map(float,vals[:6]))
                counts = tuple(map(int,vals[-2:]))
                assert all(0<=v<=512*4*64 for v in counts)
                for e,i,c in (loss[:3],loss[3:]):
                    assert 0<=e and 0<=i<=16*e+EPS
                    near([i],[fsum([4*e,c])])
                scores[case,phase,name] = loss
                fixes[case,phase,name] = counts
                if case[1:]==(0,0) and name in LABELS[:2]:
                    near(loss,previous[case[0],phase,name])
            d,e,f = masks[phase]
            pairs = [(name,LABELS[count//64]) for name,count in
                     [('level',d),('change',e)] if count in (0,64)]
            if f==0:
                pairs.append(('change','level'))
            for name,same in pairs:
                near(scores[case,phase,name],scores[case,phase,same])
                assert fixes[case,phase,name]==fixes[case,phase,same]
    decisions = {}
    for tag,cases in [('primary',[(2,0,0)]),('ten',[(10,0,0)]),('moving',offsets)]:
        summary = {}
        for name in LABELS:
            summary[name] = [average([scores[case,p,name] for case in cases]) for p in PHASES]
            near(tuple(map(float,fields('mean',tag,name))),average(summary[name]))
        delta = [c[1]-l[1] for c,l in zip(summary['change'],summary['level'])]
        wins = sum(x < -EPS for x in delta)
        decision = int(wins>=7 and mean(delta)<-EPS)
        near(tuple(map(float,fields('decision',tag,wins,decision))),[mean(delta)])
        for name in LABELS[2:]:
            for baseline in LABELS[:2]:
                near(tuple(map(float,fields('against',tag,name,baseline))),
                     [x-y for x,y in zip(average(summary[name]),average(summary[baseline]))])
        decisions[tag] = wins,decision
    assert next(rows,None) is None
    return decisions


def controls():
    old = {}
    for line in (ROOT.parent/'texture'/'replay.txt').read_text().splitlines():
        r = line.split()
        if len(r)==7 and r[3] in LABELS[:2] and r[2].isdigit():
            key = int(r[0]),int(r[2]),r[3]
            old.setdefault(key,{})[r[1]] = tuple(map(float,r[4:]))
    assert len(old)==32
    return {key:v['normal']+v['roughness'] for key,v in old.items()}


def check_article(text):
    lines = text.splitlines()
    counts = [list(map(int,row.split()[1:])) for row in lines[6:14]]
    assert [sum(x) for x in zip(*counts)] == [4122,8188,4072,257,512,255]
    table = [line for line in (ROOT/'Results.md').read_text().splitlines() if line.startswith('| ')]
    labels = ('Direct','Basis','Level','Change')
    for name,row,size in zip(labels,lines[559:563],(73800,73896,74096,74096),strict=True):
        vals = [float(x)*1e6 for x in row.split()[3:]]
        fields = [name,f'{size:,}',*[f'{vals[i]:.3f}' for i in (0,1,3,4)]]
        assert '| '+' | '.join(fields)+' |' in table
    totals = {p:[] for p in PHASES}
    for row in lines[15:559]:
        x = row.split()
        assert x[-2:]==['0','0']
        if x[0]=='2' and x[4] in ('level','change'):
            totals[int(x[3])].append(float(x[6])*(1 if x[4]=='change' else -1))
    assert all(len(v)==32 and fsum(v)>16*EPS for v in totals.values())
    assert [format(float(r.split()[-1])*1e6,'.3f') for r in lines if r.startswith('decision ')]==[
        '-0.225','-0.221','0.181']


if __name__=='__main__':
    text = (ROOT/'scores.txt').read_text()
    result = parse(text,controls())
    check_article(text)
    assert result=={'primary':(5,0),'ten':(5,0),'moving':(0,0)}
    print('PASS selector tables and decisions',result)
