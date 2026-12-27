"""Independent 64 by 64 covering proof and a direct event interpreter."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

LIMITS = Q(52,165),Q(8,17),48,61
WITNESSES = [(127,127,128),(1,0,32),(64,63,64),(44,41,128)]


def events(x,y,hit,t):
    # Integer units of one sixteenth of a millimetre.
    water = 4 if y>=0 else 0
    if hit and (x/6)**2+(y/4)**2<=1:
        water += 8
    if x<=0:
        water //= 2
    for _ in range(t-8):
        if water:
            water -= 1
    return water


def direct(u,v,n):
    # Recenter every shift into [-1/2,1/2) on the original finite patch.
    shifts = [Q((a+n//2)%n-n//2,n) for a in (u,v)]
    counts = [0]*4
    shared_sum = total = changed = 0
    for i,j in product(range(-8,9),range(-6,7)):
        x,y = i+shifts[0],j+shifts[1]
        a,b = [events(x,y,hit,10) for hit in (True,False)]
        c,d = [events(x,y,hit,12) for hit in (True,False)]
        assert a>=b and c>=d and d==0
        if a>b:
            k = int(x<=0)+2*int(y<0)
            counts[k] += 1
            assert a-b==(8,4,6,2)[k] and c-d==(8,2,4,0)[k]
        total += a-b
        shared_sum += (a-b) if b else 0
        changed += c>d
    return tuple(counts),Q(shared_sum,total),changed


def box(i,j):
    # Independent enumeration of each possible grid point. On a cell
    # the absolute values of both coordinates are monotone.
    lower = [0]*4
    upper = [0]*4
    for x in range(-7,7):
        x0 = abs(x*64+i)
        x1 = abs(x*64+i+1)
        xlo,xhi = sorted((x0,x1))
        for y in range(-5,5):
            y0 = abs(y*64+j)
            y1 = abs(y*64+j+1)
            ylo,yhi = sorted((y0,y1))
            k = int(x<0)+2*int(y<0)
            lower[k] += (2*xhi)**2+(3*yhi)**2<=(12*64)**2
            upper[k] += (2*xlo)**2+(3*ylo)**2<=(12*64)**2
    return tuple(lower),tuple(upper)


def inside(a,b,c,d):
    # Cross-multiplied versions, without the searcher's ratio routine.
    other = 4*b+6*c+2*d
    return (165-52)*8*a>=52*other and (17-8)*a<=other and 48<=a+b+c<=61


def special(i,j,low,high):
    # Verify which lattice sites vary, including any tangency.
    extra = {}
    for x in range(-7,7):
        for y in range(-5,5):
            a = i+64*x
            b = j+64*y
            f = [4*(a+du)**2+9*(b+dv)**2-144*64**2
                 for du,dv in product((0,1),repeat=2)]
            if min(f)<=0<max(f):
                extra[x,y]=f
    # Each cell is open on its left and top (larger v) edges.
    exclusions = {(0,0):[(6,0),(0,4)],(63,63):[(-7,-1),(-1,-5)]}
    implication = {(61,63):((3,-4),(3,2)),(63,62):((-5,2),(3,2))}
    for site in exclusions.get((i,j),[]):
        z = extra[site]
        assert z.count(0)==1 and z[2]>0 and min(z)==0
        del extra[site]
    if (i,j) in implication:
        p,q = implication[i,j]
        assert all(a>=b for a,b in zip(extra[p],extra[q]))
    else:
        p,q = ((-6,0),(0,-4)) if (i,j)==(0,0) else ((-1,3),(5,-1))
        assert all(a+b<=0 for a,b in zip(extra[p],extra[q]))
    assert len(extra)==3
    for hits in product([False,True],repeat=3):
        state = dict(zip(extra,hits))
        if (i,j) in implication:
            if state[p] and not state[q]:
                continue
        elif not (state[p] or state[q]):
            continue
        totals = list(low)
        for (x,y),hit in state.items():
            totals[int(x<0)+2*int(y<0)] += hit
        assert all(a<=b for a,b in zip(totals,high))
        assert inside(*totals)


def cover():
    exceptions = set()
    for i,j in product(range(64),repeat=2):
        low,high = box(i,j)
        if not all(inside(*point) for point in product(*zip(low,high))):
            exceptions.add((i,j))
            special(i,j,low,high)
    assert exceptions=={(0,0),(61,63),(63,62),(63,63)}


def roughness():
    # Use only the published analytic slope bound. No wave or network evaluation.
    count = sum(4*x*x+9*y*y<=144 for x in range(1,7) for y in range(1,5))
    assert count==13
    dry = Q('0.09')
    slope = Q('.42')-Q('.16')*(Q('.68')+Q('.22'))
    assert slope==Q('.276')
    def code(x,bits):
        y = x*(2**bits-1)
        assert y%1!=Q(1,2)
        return int(y+Q(1,2))
    assert slope/8==Q('.0345')>Q(1,31)
    assert (code(dry,4),code(dry+slope/8,4))==(1,2)
    assert code(dry,8)==23
    depths = (8,2,4)
    steps = tuple(code(dry+slope*d/16,8)-code(dry,8) for d in depths)
    assert steps==(35,9,18)
    # Relax to arbitrary counts satisfying the proven lower bounds.
    totals = [(a,b,48-a-b) for a in range(13,23) for b in range(13,36-a)]
    assert min(sum(x*y for x,y in zip(t,depths)) for t in totals)==200
    assert min(sum(x*y for x,y in zip(t,steps)) for t in totals)==887
    assert slope*200/(16*221)>Q('.0156')
    note = Path(__file__).with_name("StampShift.md").read_text()
    assert "887 code units" in note and "four or more bits" in note


def check():
    roughness()
    cover()
    import stamp_shift as s
    limits,_,_ = s.certify()
    assert limits==LIMITS
    for index,point in enumerate(WITNESSES):
        counts,ratio,total = direct(*point)
        assert counts==s.counts(*point)
        assert (ratio,total)[index//2]==limits[index]
    assert direct(1,0,1)[1:]==(Q(19,45),56)
    for u,v in product(range(1,6),range(5)):
        counts,ratio,total = direct(u,v,5)
        assert counts==s.counts(u,v,5)
        assert (ratio,total)==s.values(counts)
    print('PASS all 4096 translation cells, four exceptional cells, four sharp witnesses and 26 event controls')


if __name__=='__main__':
    check()
