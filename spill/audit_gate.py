"""Independently check the table by direct paths, clock ages and scalar materials."""
from fractions import Fraction as F
from itertools import permutations
from math import fsum, sqrt
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from trampling.check_readout import sample


def independent():
    # Assign the four signed inputs to ordered distinct positions among six slots.
    rows = {}
    for indices in permutations(range(6),4):
        history = [0]*6
        for i,q in zip(indices,(2,3,-3,-2),strict=True):
            history[i] = q
        series = []
        spill = False
        level = 0
        for q in history:
            level += q
            if level>4:
                spill = True
                level = 4
            if level<0:
                level = 0
            series.append(level)
        rows[tuple(history)] = series,spill
    return dict(sorted(rows.items()))


def moisture(z,first_open):
    # A direct path along row 1 then vertically to the destination attains
    # both lower bounds (destination height and any compulsory crossing).
    values = []
    for i in range(16):
        x,y = divmod(i,4)
        for age,v in enumerate(reversed(z)):
            if x>=2 and 6-age < first_open and v<3:
                continue
            if v>abs(y-1):
                values.append(F(1,1<<age))
                break
        else:
            values.append(F(0))
    return tuple(values)


def records(z,t):
    # Local dominance on the two sides of the edit.
    return sum(v>=1 and v>max(z[j:t-1] if j<t else z[j:],default=0)
               for j,v in enumerate(z,1))


def fmt(h):
    return ','.join(str(q) for q in h)


def check_row(tokens,left,right):
    gaps = [(abs(x-y),h,divmod(i,4)) for h in left
            for i,(x,y) in enumerate(zip(left[h],right[h],strict=True))]
    diff = [row for row in gaps if row[0]]
    assert list(map(int,tokens[2:6]))==[len({h for _,h,_ in diff}),len(left),len(diff),16*len(left)]
    high = max((v for v,_,_ in diff),default=0)
    assert F(tokens[6])==high
    if high:
        h,xy = min((h,xy) for v,h,xy in diff if v==high)
        assert tokens[7:]==[fmt(h),fmt(xy)]
        return h
    assert tokens[7:]==['-','-']


def scalar(a,b,learned):
    def render(p):
        return [sample(learned,(2*(i//4)+1)/8,(2*(i%4)+1)/8,float(v)) for i,v in enumerate(p)]
    x,y = render(a),render(b)
    return tuple(sqrt(fsum((x[i][j]-y[i][j])**2 for i in range(16) for j in axes)/16)
                 for axes in ((3,),(0,1,2)))


def audit(lines):
    it = iter(lines)
    data = independent()
    assert len(data)==360
    schedules = {'open':1,'opening':4,'closed':7}
    wet = {t:{h:moisture(z,t) for h,(z,_) in data.items()} for t in schedules.values()}
    # Of the five tested levels, only 2 permits the crossing diagonal
    # via a height-2 endpoint while the crest of height 3 blocks the wall.
    assert next(it)=='leak_levels 2'
    assert next(it)=='schedule masks distinct max_records'
    for name,t in schedules.items():
        count = len(data)
        maximum = max(records(z,t) for z,_ in data.values())
        assert next(it)==f'{name} {count*32} {count*(16 if t==4 else 32)} {maximum}'
    assert next(it)=='schedule method changed histories site_errors sites maximum first location'
    for name,t in schedules.items():
        for tag in (['all','spill','zero'] if t==4 else ['all']):
            expected = {h:w for h,w in wet[t].items()
                        if tag=='all' or data[h][1]==(tag=='spill')}
            for method,clock in [('height',1),('initial',1 if t==1 else 7),
                                 ('final',7 if t==7 else 1),('timestamps',t),('intervals',t)]:
                tokens = next(it).split()
                assert tokens[:2]==[name+'_'+tag,method]
                check_row(tokens,expected,wet[clock])
    tokens = next(it).split()
    assert tokens[:2]==['matched','open-opening']
    witness = check_row(tokens,wet[1],wet[4])
    if witness is not None:
        z = data[witness][0]
        assert next(it)==f'witness_peak_final {max(z)} {z[-1]}'
    assert next(it)=='material channel changed histories maximum first'
    for mode in ('reference','neural'):
        both = {h:scalar(wet[1][h],wet[4][h],mode=='neural') for h in data}
        for i,key in enumerate(('roughness','normal')):
            model,channel,changed,n,high,first = next(it).split()
            assert (model,channel)==(mode,key)
            maximum = max(v[i] for v in both.values())
            assert (int(changed),int(n))==(sum(v[i]>1e-12 for v in both.values()),len(data))
            assert abs(maximum-float(high))<=1e-12
            h = min(h for h,v in both.items() if maximum-v[i]<=1e-12)
            assert first==(fmt(h) if maximum else '-')
    assert next(it,None) is None


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit((HERE/'gate.txt').read_text().splitlines())
    print('Independent paths, histories, strata, witnesses and material contrasts verified')
