"""Version-dependent compressed byte counts, with exact reconstruction checks."""
from functools import partial
import zlib,bz2,lzma,platform
from frost_reuse import collect,encode,pack,unpack,N,BASE

CODECS = [('zlib',partial(zlib.compress,level=9),zlib.decompress),
          ('bzip2',partial(bz2.compress,compresslevel=9),bz2.decompress),
          ('xz',partial(lzma.compress,preset=6,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64),lzma.decompress)]


def groups(raw,k,compress,inflate):
    body = bytearray()
    index = bytearray()
    for i in range(0,N,k):
        if i:
            index.extend(len(body).to_bytes(2,'little'))
        body.extend(compress(raw[BASE+21*i:BASE+21*(i+k)]))
    assert len(index)==2*((N-1)//k)
    stream = raw[:BASE]+bytes(index)+bytes(body)
    assert stream[:BASE]==raw[:BASE]
    start = BASE+len(index)
    largest = 0
    for i in reversed(range(N)):
        group,local = divmod(i,k)
        p = BASE+2*group
        lo = start+int.from_bytes(stream[p-2:p],'little') if group else start
        hi = start+int.from_bytes(stream[p:p+2],'little') if p<start else len(stream)
        block = inflate(stream[lo:hi])
        assert len(block)==21*min(k,N-k*group)
        assert block[21*local:21*(local+1)]==raw[BASE+21*i:BASE+21*(i+1)]
        largest = max(largest,len(block)//21)
    return len(stream),len(index),largest


def main():
    data = collect()
    raw = encode([data['own',k][0] for k in ('main','both')],13,4)
    two = pack(raw,2)
    assert len(raw)==7616 and len(two)==6266
    print('Python',platform.python_version(),'zlib',zlib.ZLIB_RUNTIME_VERSION)
    print('codec input total index max_pairs saved_vs_input')
    for name,compress,inflate in CODECS:
        for label,source in [('parameters',raw[:BASE]),('whole',raw),('two',two)]:
            blob = compress(source)
            result = inflate(blob)
            assert result==source
            if label=='two':
                assert unpack(result,2)==raw
            print(name,label,len(blob),0,0 if label=='parameters' else N,len(source)-len(blob))
        for k in (N,8,1):
            size,index,count = groups(raw,k,compress,inflate)
            print(name,'group'+str(k),size,index,count,len(raw)-size)
    print('PASS exact round trips and reverse reads for all three codecs')


if __name__=='__main__':
    main()
