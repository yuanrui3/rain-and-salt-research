"""Whitelist capture fields from JPEG headers, without decoding a scan."""
import datetime as dt
from fractions import Fraction
from hashlib import sha256
import re
import struct


def require(ok, why):
    if not ok:
        raise ValueError(why)


def cut(blob, pos, count):
    require(0<=pos<=len(blob) and 0<=count<=len(blob)-pos, 'short field')
    return blob[pos:pos+count]


def tags(tiff):
    endian = {b'II':'<',b'MM':'>'}.get(tiff[:2])
    require(endian is not None,'byte order')
    def unpack(fmt, raw):
        return struct.unpack(endian+fmt, raw)
    def num(at, fmt='H'):
        return unpack(fmt, cut(tiff,at,struct.calcsize(endian+fmt)))[0]
    require(num(2)==42,'TIFF signature')
    def ifd(at, wanted):
        require(at>=8,'bad directory offset')
        n=num(at)
        require(n<=512,'IFD limit')
        cut(tiff,at+2,n*12+4)
        result={}
        for i in range(n):
            p=at+2+12*i
            key,kind,count=unpack('HHI',cut(tiff,p,8))
            if key not in wanted:
                continue
            require(key not in result,'repeated field')
            require(kind==wanted[key],'unexpected tag type')
            require(1<=count<=40 if kind==2 else count==1,'tag count')
            length=count*{2:1,3:2,4:4,5:8}[kind]
            loc=p+8 if length<=4 else num(p+8,'I')
            if length>4:
                require(loc>=8,'TIFF pointer')
            blob=cut(tiff,loc,length)
            if kind==2:
                require(blob.endswith(b'\0') and b'\0' not in blob[:-1],'string ending')
                result[key]=blob[:-1].decode('ascii').strip()
            elif kind==5:
                a,b=unpack('II',blob)
                require(a>0 and b>0,'invalid positive fraction')
                result[key]=str(Fraction(a,b))
            else:
                result[key]=num(loc,'I' if kind==4 else 'H')
        return result
    first=num(4,'I')
    base=ifd(first,{274:3,34665:4})
    require(274 not in base or 1<=base[274]<=8,'orientation')
    if 34665 in base:
        require(base[34665]!=first,'recursive IFD')
        detail=ifd(base[34665],{33434:5,33437:5,34855:3,36867:2,36881:2,37385:3,
                                37521:2,40961:3})
    else:
        detail={}
    require(34855 not in detail or detail[34855]>0,'ISO')
    stamp,sub,zone=(detail.get(i,'') for i in (36867,37521,36881))
    if sub:
        require(re.fullmatch(r'[0-9]{1,9}',sub),'subseconds')
    if zone:
        require(re.fullmatch(r'[+-](?:[01][0-9]|2[0-3]):[0-5][0-9]',zone),'UTC offset')
    nanos=None
    if stamp:
        require(re.fullmatch(r'[0-9]{4}:[0-9]{2}:[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}',stamp),'capture syntax')
        t=dt.datetime.strptime(stamp,'%Y:%m:%d %H:%M:%S')
        nanos=((t-dt.datetime(1970,1,1))//dt.timedelta(seconds=1))*10**9+int(sub.ljust(9,'0'))
    return dict(orientation=base.get(274),iso=detail.get(34855),exposure_s=detail.get(33434),
                f_number=detail.get(33437),flash_bits=detail.get(37385),colour_space=detail.get(40961),
                clock_ns=nanos,offset=zone or None,subsecond_digits=len(sub) if stamp else None)


def jpeg(raw):
    require(raw[:2]==b'\xff\xd8' and raw[-2:]==b'\xff\xd9','JPEG envelope')
    pos=2
    size=None
    exif=None
    parts={}
    nchunks=None
    for _ in range(256):
        require(pos<min(len(raw),2**20) and raw[pos]==255,'marker limit')
        while pos<len(raw) and raw[pos]==255:
            pos+=1
        code=cut(raw,pos,1)[0]
        require(code not in (0,1,216,217) and not 208<=code<=215,'standalone marker')
        n=struct.unpack('>H',cut(raw,pos+1,2))[0]
        content=cut(raw,pos+3,n-2)
        pos+=n+1
        if code==218:
            require(size is not None and len(content)>=6,'missing frame')
            break
        if code in (192,193,194):
            require(size is None and len(content)>=6,'ambiguous dimensions')
            bits,h,w,channels=struct.unpack('>BHHB',content[:6])
            require(0<w<=16384 and 0<h<=16384 and channels in (1,3,4)
                    and len(content)==6+channels*3,'dimensions')
            size=[w,h,bits,channels]
        if code==225 and content.startswith(b'Exif'):
            require(exif is None and content.startswith(b'Exif\0\0'),'ambiguous EXIF')
            exif=tags(content[6:])
        if code==226 and content.startswith(b'ICC_PROFILE\0'):
            j,total=cut(content,12,2)
            require(0<j<=total and j not in parts and nchunks in (None,total),'ICC segments')
            parts[j]=content[14:]
            nchunks=total
    else:
        raise ValueError('scan missing')
    require(len(parts)==(nchunks or 0),'incomplete profile')
    icc=sha256(b''.join(parts[i] for i in sorted(parts))).hexdigest() if parts else None
    return dict(frame=size,icc_digest=icc,has_exif=exif is not None,**(exif or {}))


def summarize(rows):
    """Only relative time and selected scientific fields leave the reader."""
    ordered=sorted(rows,key=lambda x:x['sequence'])
    require(len({r['sequence'] for r in rows})==len(rows) and len(rows)>0,'sequence IDs')
    fields=('orientation','frame','exposure_s','iso','f_number','flash_bits','colour_space',
            'icc_digest','clock_ns','offset','subsecond_digits')
    missing={field:sum(r.get(field) is None for r in ordered) for field in fields}
    changes=[field for field in fields if field!='clock_ns'
             and len({str(r.get(field)) for r in ordered})>1]
    clock=[r.get('clock_ns') for r in ordered]
    present=[t for t in clock if t is not None]
    conflict=any(b<=a for a,b in zip(present,present[1:])) or 'offset' in changes
    duplicate=len({r['digest'] for r in rows})!=len(rows)
    status=('suspended' if conflict or duplicate else
            'order evidence needed' if missing['clock_ns'] else 'monotone recorded times')
    safe=[]
    for r in ordered:
        out={k:r.get(k) for k in fields if k not in ('clock_ns','offset')}
        out.update(sequence=r['sequence'],digest=r['digest'],has_exif=r['has_exif'])
        out['relative_ns']=r['clock_ns']-clock[0] if status=='monotone recorded times' else None
        safe.append(out)
    return dict(timing=status,duplicate_bytes=duplicate,clock_conflict=conflict,
                missing=missing,varying=changes,records=safe)
