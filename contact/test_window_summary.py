"""Check dense window reductions on invented flags only."""
from itertools import product
import re
from window_summary import pack


def oracle(start,s,floor,minimum):
    active = [i+start for i,c in enumerate(s) if c=='L']
    if not active:
        return None,None,0,0,None
    holes = len(re.findall(r'(?<=L)[UC]+(?=L)',s))
    release = next((start+i for i in range(len(s)-minimum+1)
                    if start+i >= floor and set(s[i:]) == {'C'}),None)
    return active[0],active[-1],len(active),holes,release


count = 0
start = 7
for n in range(1,8):
    for letters in product('LCU',repeat=n):
        s = ''.join(letters)
        full = pack(start,s)
        for floor in (0,start+2,start+n-1,start+n):
            for minimum in (1,3):
                assert full.events(floor,minimum) == oracle(start,s,floor,minimum)
        for i in range(1,n):
            a = pack(start,s[:i])
            assert a.append(pack(start+i,s[i:])) == full
            for j in range(i+1,n):
                b = pack(start+i,s[i:j])
                c = pack(start+j,s[j:])
                assert a.append(b).append(c) == a.append(b.append(c)) == full
        count += 1

assert pack(0,iter('LC')) == pack(0,'LC')
assert pack(0,'LLULCCCUCCC').events(0,3) == (0,3,3,1,8)
for bad in (lambda: pack(0,''),lambda: pack(0,'L?C'),
            lambda: pack(0,'LU').append(pack(1,'C')),
            lambda: pack(0,'LU').append(pack(3,'C'))):
    try:
        bad()
    except ValueError:
        continue
    raise AssertionError('Invalid window accepted')
print(count,'invented streams and all two- and three-block partitions passed')

from window_replay import replay
assert replay('LLULCCCUCCC',0) == (144,(0,3,3,1,8))
assert replay('C'*4000,1500) == (144,(None,None,0,0,None))
assert replay('LU'*750+'C'*2500,1500) == (144,(0,1498,750,749,1500))
assert replay('L'*4000,1500) == (144,(0,3999,4000,0,None))
print('All 144 partitions passed on each of four invented streams.')
