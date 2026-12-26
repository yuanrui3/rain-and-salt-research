"""Compare the byte stream to direct integer packing and check round trips."""
from action_pack import pack, unpack, width
from action_codec import Codec
from recovery_window import window

for size in (1,2,3,5,255,256,257,2976317,5559936):
    for n in range(81):
        labels = [(i*311+size-1)%size for i in range(n)]
        data = pack(size,labels)
        bits = width(size)
        assert len(data)==(n*bits+7)//8
        assert int.from_bytes(data,'little')==sum(v<<(bits*i) for i,v in enumerate(labels))
        assert list(unpack(size,n,data))==labels
for args in [(3,1,b'\x03'),(3,1,b'\x04'),(3,5,b'\0'),(1,3,b'\0'),(2,-1,b'')]:
    try:
        list(unpack(*args))
    except ValueError:
        continue
    raise AssertionError('Malformed payload accepted')
for bad in (-1,3,True):
    try:
        pack(3,[bad])
    except ValueError:
        continue
    raise AssertionError('Invalid label accepted')

# Identical table and query contract at both ends, independently rebuilt index.
table = tuple((i//7)%4 for i in range(256))
a,b = Codec(table,1),Codec(table,1)
maps = [window(255,[i,-2*i,3*i]) for i in range(90)]
data = pack(a.size,(a.encode(f) for f in maps))
ranks = list(unpack(b.size,len(maps),data))
for f,r in zip(maps,ranks,strict=True):
    for d in (-1,0,1):
        for x,y in ((0,255),(43,43),(127,29)):
            for action in (False,True):
                u,v = [min(255,max(0,f(i)+d)) for i in (x,y)]
                assert b.query(r,x,y,[d] if d else [],action)==table[min(255,v+action)]-table[u]
for groups in (8,9):
    n = 8*groups
    assert len(pack(5559936,[0]*n))==23*groups
    assert len(pack(2976317,[0]*n))+8==22*groups+8
print('Byte packing, malformed streams, rebuilt index and conditional costs passed.')
