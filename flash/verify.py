"""Cross-check ZIP member metadata with an independent central-record reader."""
import hashlib
import struct
import catalog

PIN='9b7dfc413c7f1a6814251534660b5533feb3534a14d2b43828e0bb71f09b6871'


def scan(data):
    offset=0
    while offset<len(data):
        fields=struct.unpack_from('<4s6H3I5H2I',data,offset)
        sig,make,read,flags,method,tm,date,crc,packed,raw,n,m,k,disk,att,ext,pos=fields
        assert sig==b'PK\x01\x02' and disk==0 and max(packed,raw)<0xffffffff
        name=data[offset+46:offset+46+n].decode('utf-8' if flags&2048 else 'cp437')
        extra=data[offset+46+n:offset+46+n+m]
        offset+=46+n+m+k
        if pos==0xffffffff:
            j=0
            while j<len(extra):
                tag,length=struct.unpack_from('<HH',extra,j)
                if tag==1:
                    assert length>=8
                    pos=struct.unpack_from('<Q',extra,j+4)[0]
                    break
                j+=4+length
            assert pos!=0xffffffff
        yield name,pos,flags,method,crc,packed,raw
    assert offset==len(data)


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    requests=[]
    def read(spec,start,n):
        buf=catalog.segment(spec,start,n)
        requests.append((start,buf))
        return buf
    for spec in (catalog.PREPARED,catalog.RAW):
        catalog.record(spec)
    items=catalog.index(catalog.PREPARED,read)
    assert len(requests)==4
    ordered=sorted(requests)
    assert all(a+len(b)==c for (a,b),(c,d) in zip(ordered,ordered[1:]))
    assert ordered[-1][0]+len(ordered[-1][1])==catalog.PREPARED[2]
    first,data=ordered[0]
    assert hashlib.sha256(data).hexdigest()==PIN
    rows=list(scan(data))
    assert rows==[(x.filename,x.header_offset,x.flag_bits,x.compress_type,x.CRC,
                   x.compress_size,x.file_size) for x in items]
    print('Two parsers agree on all',len(rows),'records and the pinned directory digest')
    print('Metadata interval',first,'through',catalog.PREPARED[2]-1,'inclusive')
    rows.sort(key=lambda x:x[1])
    assert len(set(r[1] for r in rows))==len(rows)
    select=lambda s:s.startswith('ice_melting/') and s.endswith('.JPG')
    ice=[r for r in rows if select(r[0])]
    assert len(ice)==len(set(r[0] for r in ice))==100
    assert all(not r[2]&1 and r[3]==8 for r in ice)
    assert sum('ice_melting' in x[0] and x[0].endswith('.JPG') for x in rows)==100
    print('Unique ice JPEGs',len(ice),'deflate only, no encrypted entries')
    print('Compressed',sum(r[5] for r in ice),'extracted',sum(r[6] for r in ice))
    positions=[i for i,row in enumerate(rows) if select(row[0])]
    contiguous=positions==list(range(min(positions),max(positions)+1))
    print('Contiguous in archive',contiguous)
    if contiguous:
        a=ice[0][1]
        b=rows[positions[-1]+1][1] if positions[-1]+1<len(rows) else first
        print('Index-derived storage span',a,b-1,'inclusive, bytes',b-a)
        assert b-a>=sum(30+len(r[0])+r[5] for r in ice)
    nums=sorted(int(x[0].split('_')[-1].split('.')[0]) for x in ice)
    from collections import Counter
    print('Name suffix bounds',min(nums),max(nums),'adjacent gap counts',sorted(Counter(b-a for a,b in zip(nums,nums[1:])).items()))
    print('No image member was requested, decoded or measured.')


if __name__=='__main__':
    main()
