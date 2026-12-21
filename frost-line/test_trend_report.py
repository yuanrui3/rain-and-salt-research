from trend_table import HERE,describe,F


def main():
    note = (HERE/'TrendResults.md').read_text()
    names = [line.split()[1] for line in (HERE/'inputs.txt').read_text().splitlines()]
    data,tables = describe((HERE/'trend.txt').read_text(),names)
    assert len(names)==6 and all(note.count(block)==1 for block in tables)
    assert note.count('\n|')==16
    floors = {r[0]:F(int(r[3]),2**20) for r in (line.split() for line in
              (HERE/'floors.txt').read_text().splitlines()[1:]) if r[1]=='floor'}
    assert sum(sum(data[n,'common'][:2]) for n in names)==340
    for name in names:
        narrow,wide = ('first','common') if floors[name]<=F(1,50) else ('common','first')
        for i in (2,3):
            assert data[name,narrow][i]>=data[name,wide][i]
    print('PASS both trend tables, visit counts and allowance nesting')


if __name__=='__main__':
    main()
