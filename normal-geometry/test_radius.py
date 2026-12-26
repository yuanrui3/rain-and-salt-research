from radius import cover,packing

x = [{0},{1},{2},{3},{4},{5}]
assert cover(x,1)==[(0,1,2),(3,4,5),(6,6,6)]
assert packing(x,1)==[0,3,6]
assert len(cover(x,0))==len(packing(x,0))==7
assert cover([{0},{0},{0}],1)==[(0,3,3)]
assert cover([{0,1}],1)==[(0,0,0),(1,1,1)]
assert packing([{0,1}],1)==[0]
assert cover([],0)==[(0,0,0)]
print('Repeated changes, simultaneous gap, exact ties and singleton passed')
