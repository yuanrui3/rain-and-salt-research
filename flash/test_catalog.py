"""Check the in-memory catalog with invented offsets. No file contents or network."""
import struct
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import catalog
import verify


def sample():
    name=b'ice_melting/example.JPG'
    header=2**32+256
    x=struct.pack('<HHQ',1,8,header)
    entry=struct.pack('<4s6H3I5H2I',b'PK\x01\x02',45,45,0,8,0,33,123,36,40,
                      len(name),len(x),0,0,0,0,0xffffffff)+name+x
    start=header+500
    end=start+len(entry)
    meta=struct.pack('<4sQ2H2L4Q',b'PK\x06\x06',44,45,45,0,0,1,1,len(entry),start)
    locator=struct.pack('<4sLQL',b'PK\x06\x07',0,end,1)
    tail=struct.pack('<4s4H2LH',b'PK\x05\x06',0,0,1,1,len(entry),0xffffffff,0)
    return start,entry+meta+locator+tail


class TestDirectory(unittest.TestCase):
    def parse(self,start,tail):
        def get(spec,offset,count):
            self.assertGreaterEqual(offset,start)
            return tail[offset-start:offset-start+count]
        return catalog.index((0,1,start+len(tail),''),get)

    def test_high_offset(self):
        start,tail=sample()
        row,=self.parse(start,tail)
        self.assertEqual(row.header_offset,2**32+256)
        self.assertEqual(list(verify.scan(tail[:-98])),
                         [('ice_melting/example.JPG',row.header_offset,0,8,123,36,40)])

    def test_inconsistent_index(self):
        start,tail=sample()
        for i in (-1,-22,-42,-98,-50):
            broken=bytearray(tail)
            broken[i]^=1
            with self.subTest(offset=i),self.assertRaises(ValueError):
                self.parse(start,bytes(broken))

    def test_strict_ranges(self):
        spec=(0,1,100,'')
        with patch.object(catalog.subprocess,'run') as cmd:
            for data in (b'hi\n200 bytes 98-99/100',b'hi\n206 bytes 97-98/100',
                         b'hi\n206 bytes 98-99/101',b'h\n206 bytes 98-99/100'):
                cmd.return_value=SimpleNamespace(stdout=data,returncode=0)
                with self.subTest(data=data),self.assertRaises(ValueError):
                    catalog.segment(spec,98,2)
            cmd.return_value=SimpleNamespace(stdout=b'hi\n206 bytes 98-99/100',returncode=0)
            self.assertEqual(catalog.segment(spec,98,2),b'hi')
            cmd.reset_mock()
            for offset,length in ((-1,1),(0,0),(99,2),(0,catalog.MAX_INDEX+1)):
                with self.assertRaises(ValueError):
                    catalog.segment(catalog.PREPARED if not offset else spec,offset,length)
            cmd.assert_not_called()


if __name__=='__main__':
    unittest.main()
