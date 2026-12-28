"""Compare exact witnesses to the independent graph at and below the limits."""
from collections import Counter
from contact_rate import options,records,ROOT
from contact_rate_multiplicity import minimum,LIMITS

unique = Counter(tuple(a for a,b in v['signed']) for _,v in records().values())
assert sorted(unique.values())==[1,1,1,1,7]
cells = Counter()
for y in unique:
    for r in range(11):
        k = minimum(y,r)
        assert options(y,False,r,1,k)
        if k:
            assert not options(y,False,r,1,k-1)
        prev = options(y,False,r,1,None)
        for limit in LIMITS:
            z = options(y,False,r,1,limit)
            cells[limit,len(prev)>1,min(len(z),2)]+=1
lines = (ROOT/'contact-rate-multiplicity.txt').read_text().splitlines()
for line,k in zip(lines[7:],LIMITS,strict=True):
    ans = [cells[k,a,b] for a,b in [(0,0),(1,0),(0,1),(1,1),(1,2)]]
    assert sum(ans)==55 and list(map(int,line.split()[1:]))==ans
assert lines[11]=='40 10 20 1 1 23'
doc = (ROOT/'ContactRateMultiplicity.md').read_text()
assert '30 out of 55' in doc and '20 become inconsistent and 23 remain ambiguous' in doc
assert 'max(0, 19 − 4r)' in doc and 'max(40, 79 − 4r)' in doc
