"""Read only the public release metadata and ZIP central directory, in memory."""
from hashlib import sha256
from io import BytesIO
import json
import struct
import subprocess
import zipfile

PREPARED = (27284520, 49943397, 12839626224, 'cb861dff8f3aa96d125f80f806fc57ee')
RAW = (27284667, 49944405, 12172449443, '03dbc1ad422304010bf59e3d70efa112')
MAX_INDEX = 2*1024*1024
CURL = ['curl','-q','--silent','--location','--max-redirs','5','--proto','=https',
        '--proto-redir','=https','--connect-timeout','8','--max-time','20',
        '--header','Accept-Encoding: identity','--fail']


def record(spec):
    article, fid, size, checksum = spec
    api = f'https://api.figshare.com/v2/articles/{article}/versions/1'
    data=json.loads(subprocess.check_output(CURL+['--max-filesize','524288',api]))
    if data['doi']!=f'10.5522/04/{article}.v1' or data['license']['name']!='CC BY 4.0':
        raise ValueError('Article version or terms changed')
    item, = [v for v in data['files'] if v['id']==fid]
    if (item['size'],item['computed_md5'])!=(size,checksum):
        raise ValueError('File identity changed')
    print(data['doi'],data['license']['name'],item['name'],fid,size,checksum)


def segment(spec, start, length):
    _,fid,size,_=spec
    if start<0 or not 0<length<=MAX_INDEX or start+length>size:
        raise ValueError('Out of bounds')
    span = f'{start}-{start+length-1}'
    url=f'https://ndownloader.figshare.com/files/{fid}'
    cmd=CURL+['--max-filesize',str(length),'--range',span,
              '--write-out','\n%{response_code} %header{content-range}',url]
    res=subprocess.run(cmd,capture_output=True)
    payload,_,reply=res.stdout.rpartition(b'\n')
    if res.returncode or reply!=f'206 bytes {span}/{size}'.encode() or len(payload)!=length:
        raise ValueError(f'Expected exactly {length} bytes with range status, got '
                         f'curl {res.returncode}, status {reply[:3]!r}, length {len(payload)}')
    return payload


def index(spec,read):
    # Both public files are larger than 4 GiB. Require single-disk ZIP64
    # with no archive comment. Only query the record lengths at known offsets.
    end=spec[2]
    eocd=read(spec,end-22,22)
    if not eocd.startswith(b'PK\x05\x06') or eocd[-2:]!=b'\0\0':
        raise ValueError('Archive comment or unexpected end record')
    locator=read(spec,end-42,20)
    sig,disk,offset,disks=struct.unpack('<4sLQL',locator)
    if (sig,disk,disks)!=(b'PK\x06\x07',0,1) or offset+56!=end-42:
        raise ValueError('Unsupported ZIP64 layout')
    meta=read(spec,offset,56)
    sig,n,_,_,d0,d1,local,total,nbytes,first=struct.unpack('<4sQ2H2L4Q',meta)
    if (sig,n,d0,d1)!=(b'PK\x06\x06',44,0,0) or local!=total or first+nbytes!=offset:
        raise ValueError('Unexpected directory layout')
    directory=read(spec,first,nbytes)
    # Translate offsets only in the in-memory metadata view. No member reads.
    tail=bytearray(meta+locator+eocd)
    struct.pack_into('<Q',tail,48,0)
    struct.pack_into('<Q',tail,64,nbytes)
    with zipfile.ZipFile(BytesIO(directory+tail)) as archive:
        entries=archive.infolist()
    if len(entries)!=total or not all(0<=v.header_offset<first for v in entries):
        raise ValueError('Index inconsistency')
    print('Archive entries',total,'directory SHA256',sha256(directory).hexdigest())
    print('ZIP metadata bytes',nbytes+98)
    return entries
