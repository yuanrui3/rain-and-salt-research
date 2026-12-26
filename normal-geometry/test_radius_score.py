from radius_score import bounds

assert bounds([{0,1}],1)==([(0,2,2),(1,1,2),(2,1,1)],1,2)
assert bounds([{0},{1},{2}],1)[1:]==(2,2)
assert bounds([{0},{1},{2}],2)[1:]==(1,1)
assert bounds([{0,1,2,3,4}],1)[1:]==(3,None)
assert bounds([],1)[1:]==(0,0)
print('Invented exact radii, unresolved interval and infeasible cases passed')
