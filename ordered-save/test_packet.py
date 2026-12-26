from itertools import combinations,combinations_with_replacement
from packet import pack,unpack,NAMES
from layout_check import compare

def reject(data):
    try:
        unpack(data)
    except ValueError:
        return
    raise AssertionError('Malformed wrapper accepted')


count = 0
for width in (16,24,32):
    top = (1<<width)-1
    for e,f in combinations((0,1,2,top-1),2):
        for qs in combinations_with_replacement((0,1,2,top-1,top),3):
            table = list(zip((e,f,top),qs,strict=True))
            stats = compare(table,width)
            for name,size in stats.items():
                if size is None:
                    try:
                        pack(table,width,name)
                    except ValueError:
                        continue
                    raise AssertionError('Unordered stream accepted')
                data = pack(table,width,name)
                assert len(data)==6+size and unpack(data)==(table,width,name)
                assert pack(*unpack(data))==data
                for bad in (data[:5],data[:-1],data+b'x',bytes(4)+data[4:],
                            data[:4]+bytes([33])+data[5:],data[:5]+bytes([3])+data[6:]):
                    reject(bad)
                count += 1
assert NAMES==('Raw','Columns','Interleaved')
print('PASS',count,'wrapped layouts, exclusions and format checks')
