"""Pipeline checks using invented logs exclusively."""
import json
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from stable_score import load,report,fmt,score


def write(root):
    wet = [600,2,90,6,.5,1]
    cold = [600,-1,60,0,0,0]
    with (root/'finer.jsonl').open('w') as a,(root/'pairs.jsonl').open('w') as b:
        for i in range(512):
            for j in range(2):
                events = ([cold,wet] if j else [wet,cold])+[cold]
                for k,f in enumerate((a,b)):
                    arrival = ((i%27)+j+k)/32
                    response = (1+k)*j/8
                    f.write(json.dumps([i,'train',2,events,[[arrival,0,response],[1,0,1]]])+'\n')
        for f in (a,b):
            f.write('stop before here\n')


class Pipeline(unittest.TestCase):
    def test_pipeline(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            write(root)
            text = report(root)
            lines = text.splitlines()
            self.assertEqual(lines[:6],['components 1 1024 1024','nights 512 512 0 512 0',
                                        'stable 0 1 0 0','within 2 27','within 10 27','union 28'])
            for method in ('uniform5','uniform8','union'):
                self.assertIn('control '+method+' 1024 512 0 0',lines)
            for method in ('constant','stable'):
                self.assertIn('control '+method+' 0 0 512 512',lines)
            self.assertEqual(lines[-2:],['floor 2 0.062500000000 0.000000000000 0.062500000000',
                                         'floor 10 0.125000000000 0.000000000000 0.125000000000'])
            f = root/'pairs.jsonl'
            f.write_text(f.read_text().replace('train','other',1))
            with self.assertRaises(AssertionError):
                load(root,512)

    def test_chain(self):
        nights = [((0.,.25),(.5,.75)),((.25,.5),(1.,1.))]
        rows = [((0.,.5),(.75,0.)),((.125,.5),(0.,.25))]
        results = list(score(nights,[rows,rows]))
        self.assertEqual(results[1],('nights',2,0,1,1,1))
        self.assertEqual(results[-1],('floor',10,'0.000000000000','0.312500000000','0.312500000000'))
        self.assertIn(('control','stable',0,0,1,1),results)

    def test_capacity(self):
        for n in (31,32):
            nights = [((i/32,)*2,((i+1)/32,)*2) for i in range(n)]
            rows = [((0.,1.),(1.,0.))]*n
            results = list(score(nights,[rows,rows]))
            self.assertEqual(results[2],('stable',n,n+1,n.bit_length(),int(n==31)))

    def test_fmt(self):
        self.assertEqual(fmt(F(1,2*10**12)),'0.000000000000')
        self.assertEqual(fmt(F(3,2*10**12)),'0.000000000002')
        self.assertEqual(fmt(F(1,3)),'0.333333333333')


if __name__=='__main__':
    unittest.main()
