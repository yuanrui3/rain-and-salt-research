"""Confirm the illustrative counterexample by counting events, including ties."""
from windows_all import partition

def count(t,delay):
    return sum(t-delay>=age for age in (4,6))


assert all(count(t,0)==count(t,3) for t in (0,10))
assert [count(6,d) for d in (0,1,3)]==[2,1,0]
assert count(6,2)==1
assert partition(10,[([0,3],[4,6])]) is None
assert partition(10,[([0,2],[4,6])])==[0,1]
print('PASS missed intermediate state and safe gap equality')
