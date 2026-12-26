"""Verify reported counts, first maxima and byte costs independently."""
from pathlib import Path
import re


def check(text,n=2218):
    rows = [[part.strip() for part in line[1:-1].split('|')]
            for line in text.splitlines() if re.match(r'^\| [148] \| ',line)]
    assert [row[0] for row in rows[:3]]==['1','4','8']
    offset = 3
    prior = None
    def num(x):
        v = int(x.replace(',',''))
        assert x==format(v,',') and v>=0
        return v
    for key,status,cost in rows[:3]:
        b = int(key)
        if status!='exact':
            assert cost=='—'
            if status=='failed joint stream':
                continue
            assert re.fullmatch(r'(unresolved|failed) at -[234] °C record \d+( query \d+)? \((probe|accounting|stream|reference)\)',status)
            continue
        group = rows[offset:offset+4]
        offset += 4
        seen = []
        signatures = []
        for t,row in zip(('-2','-3','-4','All'),group,strict=True):
            assert row[:2]==[key,t] and len(row)==9
            values = list(map(num,row[2:8]))
            changes,ends,individual,shared,full,peak = values
            m,i = map(int,row[8][1:-1].split(', '))
            assert row[8]==f'({m}, {i})' and 0<=i<n
            assert changes*b==individual and full%(2**b-1)==0
            active = full//(2**b-1)
            assert active<=changes<=721*active
            assert active*b<=shared<=min(individual,full)
            assert peak<=min(shared,2**b-1) and shared<=active*peak
            if t!='All':
                assert m==int(t) and ends==2*n and active<=n
                seen.append((values,row[8]))
                signatures.append((changes,active))
            else:
                assert values[:5]==[sum(col) for col in zip(*(v[:5] for v,w in seen))]
                winner,witness = max(seen,key=lambda pair:pair[0][-1])
                assert peak==winner[-1] and row[8]==witness
                assert num(cost)==(individual+7)//8
        assert prior is None or prior==signatures
        prior = signatures
    assert offset==len(rows)


if __name__=='__main__':
    check(Path(__file__).with_name('Results.md').read_text())
    print('PASS width-independent coordinates, pooling, byte cost and query bounds')
