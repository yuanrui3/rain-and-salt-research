"""Aggregate byte costs for the paired normal test."""
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
TIMES = (2,3,7,8,10,12,13,14,16)
MAIN = (3,7,8,10)
MODES = ('Separate','Coupled','Chart','Linear','Arc')
SPATIAL = ('Direct','Cosine','Split')
PRIMARY = ('analytic','Split','out','Linear')


def parse(lines):
    rows = {}
    assert lines[0].split()==('time material spatial grid mode independent three four deflate tag3 tag4').split()
    for line in lines[1:]:
        t,material,spatial,grid,mode,i,a,b,z,tag3,tag4 = line.split()
        key = int(t),material,spatial,grid,mode
        assert key not in rows
        i,a,b,z = map(int,(i,a,b,z))
        assert 44<=i<=480 and 45<=b<=a<=min(i+1,480) and 4<z<=480
        for cost,tag,m in ((a,tag3,3),(b,tag4,4)):
            if cost==480:
                assert tag=='raw'
            else:
                assert len(tag)==4 and set(tag)<=set('0123'[:m])
        if b<a:
            assert '3' in tag4
        if b==a:
            assert tag4==tag3
        rows[key] = (i,a,b,z,tag3,tag4)
    assert set(rows)==set(product(TIMES,('analytic','table','neural'),SPATIAL,('out','in'),MODES))
    return rows


def aggregate(rows):
    n = len(rows)
    sums = [sum(x[j] for x in rows) for j in range(4)]
    def record(k):
        wins = sum(r[2]<r[k] for r in rows)
        ties = sum(r[2]==r[k] for r in rows)
        return f'{wins}/{ties}/{n-wins-ties}'
    tags = []
    for j in (4,5):
        merged = ''.join(row[j] for row in rows if row[j]!='raw')
        raw = sum(row[j]=='raw' for row in rows)
        counts = [merged.count(str(i)) for i in range(j-1)]
        assert sum(counts)+4*raw==4*n
        tags += ['/'.join(map(str,counts)),raw]
    return (n,476*n,480*n,*sums,*(sums[k]-sums[2] for k in (0,1,3)),
            *(record(k) for k in (0,1,3)),*tags)


def table(rows):
    def line(values):
        return '| '+' | '.join(map(str,values))+' |'
    groups = [('Primary',[rows[(t,)+PRIMARY] for t in MAIN])]
    for spatial,mode,main in product(SPATIAL,MODES,(True,False)):
        items = [r for (t,_,s,_,m),r in rows.items() if s==spatial and m==mode and (t in MAIN)==main]
        assert len(items)==(24 if main else 30)
        groups.append((f'{spatial} {mode} '+('four' if main else 'five'),items))
    groups.append(('All',list(rows.values())))
    values = [(key,aggregate(items)) for key,items in groups]
    primary = values[0][1]
    visits = [('Time','Independent','Three','Four','DEFLATE','Three modes','Four modes')]
    visits += [(t,*rows[(t,)+PRIMARY]) for t in TIMES]
    totals = [('Group','N','Fixed','Indexed','Independent','Three','Four','DEFLATE')]
    wins = [('Group','Δ independent','Δ three','Δ DEFLATE','vs independent','vs three','vs DEFLATE')]
    counts = [('Group','Three modes','Three raw','Four modes','Four raw')]
    for label,v in values:
        totals.append((label,*v[:7]))
        wins.append((label,*v[7:13]))
        counts.append((label,*v[13:]))
    def build(group):
        return '\n'.join([line(group[0]),line(['---']*len(group[0])),*map(line,group[1:])])
    return primary,list(map(build,(visits,totals,wins,counts)))


if __name__=='__main__':
    summary,tables = table(parse((HERE/'fold.txt').read_text().splitlines()))
    print(summary,*tables,sep='\n\n')
