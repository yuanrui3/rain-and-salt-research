from layout_check import compare

for b in (16,24,32):
    m = (1<<b)-1
    good = compare([(4,0),(5,4),(m,5)],b)
    assert good['Raw']==5*b//8 and all(good.values())
    crossing = compare([(4,0),(5,3),(m,5)],b)
    assert crossing['Columns'] and crossing['Interleaved'] is None
    unsorted = compare([(4,3),(5,2),(m,8)],b)
    assert unsorted['Columns'] is None and unsorted['Interleaved'] is None
    endpoints = compare([(0,0),(m,m)],b)
    assert all(endpoints.values())
    assert compare([(i,i) for i in range(100)]+[(m,m)],b)['Interleaved']<201*b//8
print('PASS raw identity and layout eligibility for synthetic 16, 24 and 32-bit records')
