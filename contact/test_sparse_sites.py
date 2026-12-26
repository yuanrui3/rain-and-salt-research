"""Enumerate site assignments, including the failure at a tied majority."""
from collections import Counter
from itertools import product
from math import comb
from recovery_window import size


def total(m,k,M):
    return M*sum(comb(m,j)*(M-1)**j for j in range(k+1))


for m in range(1,8):
    for M in range(1,5):
        histogram = Counter(m-max(Counter(row).values()) for row in product(range(M),repeat=m))
        for k in range((m+1)//2):
            assert sum(histogram[j] for j in range(k+1))==total(m,k,M)
        if M>1 and m%2==0:
            assert sum(histogram[j] for j in range(m//2+1))<total(m,m//2,M)
M = size(255)
print(M,[(k,(total(16,k,M)-1).bit_length()) for k in range(8)],(M**16-1).bit_length())
assert M==5559936
assert [(total(16,k,M)-1).bit_length() for k in range(3)]==[23,49,75]
assert (M**16-1).bit_length()==359
