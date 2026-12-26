"""Enumerate short monotone reach maps including repeated ranks and exact cuts."""
from itertools import combinations,combinations_with_replacement
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).resolve().parents[1]/'grid-cover'))
from construct import greedy

passed = blocked = ties = 0
for m in (1,2,3):
    # Two interior cuts per unit interval, one on each internal boundary.
    for length in range(5):
        for ticks in combinations(range(1,3*m),length):
            labels = [(j//3,j%3!=0) for j in ticks]
            for reach in combinations_with_replacement(range(length+1),length+1):
                if any(j<i for i,j in enumerate(reach)):
                    continue
                records,reason = greedy([None]*length,labels,m,reach.__getitem__)
                if reason is not None:
                    blocked += 1
                    continue
                words = [x for end,q in records for x in (q,end)]
                assert words==sorted(words) and words[-1]==m
                ties += int(len(set(words))<len(words))
                passed += 1
assert passed>0 and blocked>0 and ties>0
print('PASS',passed,'successful greedy tables,',ties,'with equal neighbors and',blocked,'blocked controls')
