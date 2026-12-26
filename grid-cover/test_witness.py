"""Additional endpoint witnesses selected from the completed grid report."""
from witness import distances

assert distances(1,65535)==[(7000,),(1630,4920,5030),(1050,4270,4530)]
assert distances(3973,16777215)==[(),(),(3790,4050)]
assert distances(36504,16777215)==[(),(1670,4140,6410),()]
print('PASS direct replay of the three distinct blocked cells at 90 digits')
