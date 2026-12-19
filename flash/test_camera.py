"""Invented camera tags and sequence summaries. Never contact the network."""
import datetime as dt
import hashlib
import struct
import unittest
import camera


def exif(order='<',time='2024:05:06 12:34:56'):
    def pack(fmt,*x):
        return struct.pack(order+fmt,*x)
    def entry(k,t,n,v):
        return pack('HHI',k,t,n)+v.ljust(4,b'\0')
    start=b'II' if order=='<' else b'MM'
    ifd0=pack('H',2)+entry(274,3,1,pack('H',6))+entry(34665,4,1,pack('I',38))+pack('I',0)
    block=38+2+8*12+4
    tags=[entry(33434,5,1,pack('I',block)),entry(33437,5,1,pack('I',block+8)),
          entry(34855,3,1,pack('H',125)),entry(36867,2,20,pack('I',block+16)),
          entry(36881,2,7,pack('I',block+36)),entry(37385,3,1,pack('H',9)),
          entry(37521,2,4,b'125\0'),entry(40961,3,1,pack('H',1))]
    data=pack('IIII',1,100,22,10)+time.encode()+b'\0-05:00\0'
    return start+pack('HI',42,8)+ifd0+pack('H',8)+b''.join(tags)+pack('I',0)+data


def packet(tags=None,profile=True,extra=b''):
    def mark(code,blob):
        return bytes([255,code])+struct.pack('>H',len(blob)+2)+blob
    app=mark(225,b'Exif\0\0'+tags) if tags is not None else b''
    icc=mark(226,b'ICC_PROFILE\0\1\1fixture') if profile else b''
    frames=mark(192,struct.pack('>BHHB',8,72,96,1)+b'\1\x11\0')
    # No pixel stream is needed. The reader must stop before this sentinel.
    return b'\xff\xd8'+app+icc+extra+frames+mark(218,b'\1\1\0\0\x3f\0')+b'no-pixels\xff\xd9'


class Tests(unittest.TestCase):
    def test_iso_ii_and_mm(self):
        for order in ('<','>'):
            result=camera.jpeg(packet(exif(order)))
            self.assertEqual(result['frame'],[96,72,8,1])
            self.assertEqual(result['exposure_s'],'1/100')
            self.assertEqual(result['f_number'],'11/5')
            self.assertEqual(result['orientation'],6)
            self.assertEqual(result['iso'],125)
            self.assertEqual(result['flash_bits'],9)
            self.assertEqual(result['colour_space'],1)
            self.assertEqual(result['offset'],'-05:00')
            stamp=dt.datetime(2024,5,6,12,34,56,tzinfo=dt.timezone.utc)
            self.assertEqual(result['clock_ns'],int(stamp.timestamp())*10**9+125000000)
            self.assertEqual(result['icc_digest'],hashlib.sha256(b'fixture').hexdigest())
            self.assertNotIn('no-pixels',str(result))

    def test_missing_fields(self):
        v=camera.jpeg(packet(profile=False))
        self.assertFalse(v['has_exif'])
        self.assertIsNone(v['icc_digest'])
        out=camera.summarize([dict(v,digest='x',sequence=12)])
        self.assertEqual(out['timing'],'order evidence needed')
        self.assertEqual(out['missing']['clock_ns'],1)

    def test_bad_tags(self):
        bad=[b'',b'II',exif()[:25],exif(time='2024:02:31 12:00:00')]
        for offset,token in [(4,b'\xff'*4),(18,b'\0\0'),(30,b'\x08\0\0\0'),
                             (48,b'\xff'*4),(144,b'\0'*4),(42,b'\3\0')]:
            v=bytearray(exif())
            v[offset:offset+len(token)]=token
            bad.append(bytes(v))
        for i,t in enumerate(bad):
            with self.subTest(case=i),self.assertRaises(ValueError):
                camera.jpeg(packet(t))

    def test_bad_jpeg(self):
        pkt=packet(exif())
        for broken in (pkt[:-1],pkt[1:],pkt.replace(b'\xff\xc0',b'\xff\xe0'),
                       pkt.replace(b'ICC_PROFILE\0\1\1',b'ICC_PROFILE\0\1\2'),
                       pkt[:4]+b'\0\1'+pkt[6:]):
            with self.assertRaises(ValueError):
                camera.jpeg(broken)

    def test_temporal_controls(self):
        a=dict(clock_ns=100,sequence=1,has_exif=True,digest='x')
        b=dict(a,clock_ns=240,sequence=2,digest='y')
        result=camera.summarize([b,a])
        self.assertEqual(result['records'][1]['relative_ns'],140)
        for delta in (dict(digest='x'),dict(clock_ns=100),dict(clock_ns=51),dict(offset='+01:00')):
            self.assertEqual(camera.summarize([a,dict(b,**delta)])['timing'],'suspended')
        with self.assertRaises(ValueError):
            camera.summarize([a,a])

    def test_metadata_summary(self):
        rows=[]
        for i in range(100):
            data=camera.jpeg(packet(exif()))
            data['clock_ns']+=i*10**9
            rows.append(dict(data,sequence=4400+i,digest=hashlib.sha256(str(i).encode()).hexdigest()))
        checked=camera.summarize(rows[::-1])
        self.assertEqual(checked['records'][-1]['relative_ns'],99*10**9)
        self.assertFalse(any(checked['missing'].values()))
        self.assertFalse(checked['varying'])
        self.assertFalse(checked['duplicate_bytes'])
        self.assertNotIn('2024',str(checked['records'][0].get('relative_ns')))
        rows[29]['iso']=250
        rows[35].pop('clock_ns')
        result=camera.summarize(rows)
        self.assertEqual(result['timing'],'order evidence needed')
        self.assertEqual(result['varying'],['iso'])
        self.assertTrue(all(r['relative_ns'] is None for r in result['records']))


if __name__=='__main__':
    unittest.main()
