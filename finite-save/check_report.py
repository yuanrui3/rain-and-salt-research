"""Check reported maxima, lengths, grid sizes and paired control constraints."""
from fractions import Fraction as Q
from pathlib import Path
import re


def interval(text):
    parts = text.strip('[]').split(', ')
    assert len(parts) in (1,2) and all(re.fullmatch(r'[01]\.\d{15}',v) for v in parts)
    a,b = Q(parts[0]),Q(parts[-1])
    assert 0<=a<=b<=1 and b-a<=Q(2,10**15)
    return a,b


def check(text,n=27217):
    tables = []
    for body in re.findall(r'(?m)(?:^\|.*\|\n)+',text):
        tables.append([[x.strip() for x in row.split('|')[1:-1]]
                       for row in body.splitlines()[2:]])
    summary,witness,fields = tables
    assert list(map(len,tables))==[13,39,52]
    bits = (16,24,32,48)
    expected = {'Ideal'}|{f'{name} {p}' for p in bits for name in ('Edges','Heats','Both')}
    assert {r[0] for r in summary}==expected
    counts = {}
    passing = []
    for name,size,empty,unique,worst,zero,length in summary:
        rows = [r for r in witness if r[0]==name]
        shade = [r for r in fields if r[0]==name]
        assert [r[1] for r in rows]==['-2','-3','-4']
        assert [r[1] for r in shade]==['-2','-3','-4','All']
        assert int(worst)==max(int(r[2]) for r in rows)
        assert zero==('yes' if any(r[6]=='yes' for r in rows) else 'no')
        a,b = interval(length)
        branch = []
        for _,temp,peak,ordinal,code,h,flag,span in rows:
            assert 0<=int(peak)<=721 and int(ordinal)>=0 and 0<=int(code)<n
            assert 0<=Q(h)<1 and (Q(h)==0)==(int(ordinal)==0)
            assert flag in ('yes','no')
            low,high = interval(span)
            assert (int(peak)>2)==(high>0 or flag=='yes')
            branch.append((low,high))
        assert max(lo for lo,hi in branch)<=b and a<=sum(hi for lo,hi in branch)
        for c in (2,3):
            values = [Q(r[c]) for r in shade]
            assert min(values)>=0 and max(values[:3])==values[3]<=2
        e,u = int(empty),int(unique)
        assert 0<=e<n and 1<=u<=n-e
        counts[name] = e,u
        if name.startswith('Both'):
            p = int(name.split()[1])
            assert int(size)==(n-1)*(p//8)+n*(p//8)
            if int(worst)<=2:
                passing.append((int(size),p))
        else:
            assert size==''
        if name=='Ideal':
            assert int(worst)==2 and (e,u)==(0,n)
    for p in bits:
        e,u = counts[f'Edges {p}']
        assert e+u==n and counts[f'Heats {p}'][0]==0
        assert counts[f'Both {p}'][0]==e
        assert counts[f'Both {p}'][1]<=counts[f'Heats {p}'][1]
    if passing:
        size,p = min(passing)
        assert f'smallest passing precision was {p} bits' in text
        assert f'used {size:,} bytes at {p} bits' in text
    else:
        assert 'None of the fully rounded tables achieved' in text


if __name__=='__main__':
    check(Path(__file__).with_name('Results.md').read_text())
    print('PASS all configurations, storage, intervals and channel maxima')
