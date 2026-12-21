"""Read the eight-second comparison without loading the original material."""
from itertools import product
from math import isfinite,isclose
from coherence import decision

MATERIALS = ('analytic','table','neural')
GROUPS = ('plane','outside')
ORIGINS = tuple(product(range(4),repeat=2))


def parse(lines):
    rows = {}
    for line in lines:
        p = line.split()
        assert len(p)==18
        key = p[0],(int(p[1]),int(p[2])),p[3]
        assert key not in rows
        nums = list(map(float,p[4:12]))
        assert all(map(isfinite,nums))
        point,d,b,c,within,total,s1,s2 = nums
        assert min(s1,s2)>=0
        assert isclose(d+b,within,abs_tol=1e-16,rel_tol=1e-10)
        assert isclose(within+c,total,abs_tol=1e-16,rel_tol=1e-10)
        # Cauchy bounds with at most 221*220/2 and 20*19/2 pairs.
        assert abs(b+c)<=156*s1+1e-16
        assert abs(c)<=14*s2+1e-16
        assert [decision(v) for v in (point,d,within,total)]==p[12:16]
        assert set(p[16:])<={'win','loss','tie'}
        rows[key] = nums,p[12:]
    assert set(rows)==set(product(MATERIALS,ORIGINS,GROUPS))
    return rows


def summary(rows):
    for m,g in product(MATERIALS,GROUPS):
        counts = [0]*7
        for origin in ORIGINS:
            point,d,within,total,old0,old5 = rows[m,origin,g][1]
            counts[6] += (point!=old0)+(total!=old5)
            if 'tie' in (point,total):
                counts[4] += 1
            elif point==total:
                counts[5] += 1
            else:
                counts[0 if point=='win' else 1] += 1
                counts[2] += d==point
                counts[3] += within==point
        assert sum(counts[i] for i in (0,1,4,5))==16
        yield m,g,*counts


def verdict(rows):
    values,labels = rows['analytic',(0,0),'plane']
    centre,diag,within,full = labels[:4]
    return centre=='win' and diag=='win' and full=='loss',within=='win' and full=='loss'


if __name__=='__main__':
    from pathlib import Path
    data = parse(Path(__file__).with_name('coherence.txt').read_text().splitlines())
    print(*verdict(data))
    print(data['analytic',(0,0),'plane'])
    for row in summary(data):
        print(*row)
