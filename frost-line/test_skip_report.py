"""Verify summary tables and the distinction between retained and recomputed flags."""
from skip_table import HERE,describe


def main():
    data,tables = describe((HERE/'skip.txt').read_text(),(HERE/'trend.txt').read_text())
    text = (HERE/'SkipResults.md').read_text()
    assert len(data)==12 and text.count('\n|')==16
    assert all(text.count(t)==1 for t in tables)
    for tag in ['common','first']:
        records = [r for (name,t),r in data.items() if t==tag]
        assert len(records)==6 and sum(r[0] for r in records)==334
        assert sum(r[4]==0 for r in records)==int(tag=='first')
        totals = tuple(sum(r[i] for r in records) for i in (1,2,3))
        minima = sorted(r[4] for r in records if r[4] is not None)
        if tag=='common':
            assert totals==(322,0,0) and minima==[8,8,18]
        else:
            assert totals==(322,53,54) and minima==[0,8,18]
            assert data['mars_hot_16.txt',tag][:5]==(56,54,53,54,0)
            assert data['CR_16.txt',tag][4] is None
    print('PASS both tables, all one-deletion counts and prior ties')


if __name__=='__main__':
    main()
