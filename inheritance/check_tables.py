"""Independently recover table entries from the serialized per-schedule rows."""
from fractions import Fraction as F
from pathlib import Path
from collections import defaultdict


def check(raw,article):
    index = defaultdict(dict)
    for line in raw.splitlines():
        r = line.split()
        if r[0]=='errors':
            index[r[1],r[2]][r[3],r[4]] = list(map(F,r[5:]))
        if r[0] in ('counts','terms'):
            index[r[1],r[2]][r[0],r[3],r[4]] = list(map(F,r[5:]))
        if r[0]=='boundary':
            index[r[1],r[2]]['boundary',r[3]] = list(map(F,r[4:]))
        if r[0]=='gates':
            index[r[1],r[2]]['gates'] = list(map(F,r[3:]))
    tables = []
    for paragraph in article.split('\n\n'):
        if paragraph.startswith('|'):
            tables.append([[s.strip() for s in row.strip('|').split('|')]
                          for row in paragraph.splitlines()[2:]])
    assert list(map(len,tables))==[4,8,4,6,2]
    def confirm(cells,name,values):
        assert cells[0]==name and len(cells)==len(values)+1
        for actual,expected in zip(cells[1:],values,strict=True):
            assert abs(F(actual)-expected)<=abs(expected)/10**7, (name,actual,expected)
    def average(v):
        return (v[2]+v[3])/2
    repairs = []
    for j,(key,name) in enumerate(zip([('10','3600'),('2','3600'),('0','3600'),('10','60')],
            ['10 s / 1 h','2 s / 1 h','Continuous / 1 h','10 s / 60 s'],strict=True)):
        r = index[key]
        ff,cf,fc,cc = [average(r['ice',path]) for path in ('FF','CF','FC','CC')]
        confirm(tables[0][j],name,[ff,cf,fc,cc,cc-fc,cc-cf])
        if j<3:
            repairs.append((cc,cf,fc))
        for t,when in enumerate(('early','late')):
            wins_cf,wins_fc,ties = r['counts','ice',when]
            confirm(tables[1][2*j+t],name+' '+when,
                    [r['ice',path][2+t] for path in ['CC','FC','CF']]+[wins_fc,wins_cf,ties])
        confirm(tables[2][j],name,r['boundary','ice']+r['boundary','rime']+r['gates'])
    primary = index['10','3600']
    for j,field in enumerate(['ice','rime','continuous','packed','rough','normal']):
        cells = [primary[field,p] for p in ('CC','FC','CF')]
        confirm(tables[3][j],field,[average(v) for v in cells]+[v[4] for v in cells])
    for j,when in enumerate(('early','late')):
        v = primary['terms','ice',when]
        confirm(tables[4][j],when,v+[sum(v)])
    margin = F(1,10**9)
    if all(fc+margin<min(cc,cf) for cc,cf,fc in repairs):
        start = '**Repairing the earlier weather calculation saved more'
    elif all(cf+margin<min(cc,fc) for cc,cf,fc in repairs):
        start = '**Repairing the skipped interval saved more'
    else:
        start = '**Neither repair met the strict rule'
    assert article.splitlines()[2].startswith(start)
    assert 'The same '+raw.split()[1]+' previously inspected synthetic storm pairs' in article


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder = Path(__file__).resolve().parent
    check((folder/'results.txt').read_text(),(folder/'Results.md').read_text())
    print('PASS all five tables and decision from archived rows')
