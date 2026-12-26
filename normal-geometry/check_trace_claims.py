"""Check budgets, phases and packing claims across four independent reports."""
from pathlib import Path
from math import comb


def rows(text,tag):
    return [[v.strip().replace(',','') for v in line.split('|')[2:-1]]
            for line in text.splitlines() if line.startswith('| '+tag+' |')]


def check(raw,gate,schedules,radii,paper,guide):
    count = int(rows(raw,'Joint')[0][1])
    base, = rows(gate,'Raw')
    grouped, = rows(gate,'Canonical')
    n = int(grouped[0])
    assert int(base[0])==count
    assert f'removed {count-n:,} boundaries' in gate
    assert f'left {n:,} sequences' in paper
    assert f'reduced the count to {n:,} sequences' in guide
    for vals in (base,grouped):
        size,bits,spare,free = map(int,vals)
        assert bits==(size-1).bit_length()==17
        assert size+spare==45247 and size+free==65536
    symbols = int(gate.split(' canonical symbols.')[0].split()[-1])
    assert f'{comb(symbols,2):,} unordered pairs' in gate
    assert f'all {symbols} representative fields' in paper
    assert f'Across {comb(symbols,2):,} pairs' in paper
    for path in ('First','Second'):
        (separation,misses), = rows(gate,path)
        assert int(misses)==0 and float(separation)>1e-10

    for name,expected,step in [('Canonical',n,20),('Raw',count,30)]:
        schedule = [list(map(int,v)) for v in rows(schedules,name)]
        assert [p[0] for p in schedule]==[10,20,30,60,120,300,600,1200,3600,7200]
        assert schedule[0][2]==schedule[0][4]==expected
        assert min(t for t,m,*_,fit in schedule if m==fit)==step
        for t,m,lo,p,hi,q,fit in schedule:
            assert t==10*m and 0<=p<m and 0<=q<m and lo<=hi
            assert (fit==m)==(hi<=45247) and (fit==0)==(lo>45247)
        _,_,lo,_,hi,_,_ = schedule[1]
        if name=='Canonical':
            assert f'at most {hi:,} grouped records' in paper
            assert f'grouped count is {hi:,}' in guide
        else:
            assert f'at least {lo:,} records' in paper
            assert f'raw count is {hi:,}' in guide
        label = 'Grouped' if name=='Canonical' else 'Raw'
        entries = [list(map(int,v)) for v in rows(radii,label)]
        assert [v[2] for v in entries]==[0,1,2]
        for total,multi,r,pack,cover in entries:
            assert total==expected and multi==0
            assert pack==cover==(total+2*r)//(2*r+1)
        assert entries[0][3]>45247>=entries[1][4]
        assert f'{entries[1][4]:,} for {label.lower()}' in paper or (
            label=='Raw' and f'{entries[1][4]:,} records for raw' in paper)
        if name=='Canonical':
            assert f'{entries[1][4]:,} grouped records' in guide


def run(folder):
    docs = [(folder/name).read_text() for name in ('TraceCapacityResults.md','EffectiveTraceResults.md',
            'CadenceResults.md','RadiusResults.md','../PAPER.md','RestartGuide.md')]
    check(*docs)
    for i,s in [(0,'95333'),(1,'38,781'),(1,'86,748'),(2,'43,539'),(2,'47,717'),
                (3,'28,916'),(3,'31,778'),(4,'86,748'),(5,'47,842')]:
        broken = docs.copy()
        assert s in docs[i]
        broken[i] = docs[i].replace(s,'99')
        try:
            check(*broken)
        except (AssertionError,ValueError):
            continue
        raise AssertionError(s)
    print('Trace counts, schedules and covers matched. Nine alterations rejected.')


if __name__=='__main__':
    run(Path(__file__).resolve().parent)
