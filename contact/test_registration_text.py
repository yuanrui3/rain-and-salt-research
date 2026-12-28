from pathlib import Path
from collections import Counter
base=Path(__file__).resolve().parent
def load(name):
    return (base/name).read_text()
def rows(suffix):
    return [s.split() for s in load('registration'+suffix+'.txt').splitlines()[1:]]
def check(name,expected):
    table=[s for s in load(name+'.md').splitlines() if s.startswith('| ')]
    assert table[2:]==['| '+' | '.join(row)+' |' for row in expected]

scores=rows('')
assert len(scores)==45 and all(a[0]!='reverse' for a in scores)
check('Registration',[[r[0]]+[f'{float(r[j])*1e6:.1f}' for j in [2,4,3,5]] for r in scores
                      if r[0] in ('2','8','12') and r[1]=='neural'])
assert 'no strict ranking' in load('Registration.md')
counts=Counter(r[6] for r in rows('-rank') if r[0]!='order')
assert counts==dict(reverse=3,stable=111,split=22,tie=44)
assert '3 of 114 strict comparisons' in load('RegistrationRank.md')
assert '66 registered ties, 22' in load('RegistrationRank.md')
radii=rows('-radius')
check('RegistrationRadius',[[a[0],f'{float(a[2])*1e6:+.3f}'.replace('-','−'),
                             f'{float(b[2])*1e6:+.3f}',b[3]] for a,b in zip(radii[::2],radii[1::2])])
counts=rows('-count')
assert [(r[0],r[2],r[3]) for r in counts]==[('3','32','32'),('7','40','40'),('8','40','40')]
assert '32 of 221 sites at 3 seconds' in load('RegistrationCount.md')
assert '40 at both 7 and 8 seconds' in load('RegistrationCount.md')
