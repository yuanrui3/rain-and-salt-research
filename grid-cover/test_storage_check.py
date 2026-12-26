from storage_check import check,read,serialize

for p in (16,24,32,48):
    m = (1<<p)-1
    check([(m,0)],p)
    table = [(0,m),(1,0),(m-1,0),(m,1)]
    check(table,p)
    encoded = serialize(table,p)
    for bad in (b'',encoded[:-1],encoded[p//8:],bytes(len(encoded))):
        try:
            read(bad,p)
        except ValueError:
            continue
        raise AssertionError('Malformed data accepted')
    for invalid in ([],[(m-1,0)],[(m,m+1)],[(1,2),(1,3),(m,4)]):
        try:
            serialize(invalid,p)
        except ValueError:
            continue
        raise AssertionError('Malformed table accepted')
assert serialize([(1,258),(65535,65534)],16).hex()=='01000201feff'
print('PASS byte costs, singleton, all four widths and malformed streams')
