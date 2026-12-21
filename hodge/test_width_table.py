import unittest
from width_table import parse,verdict,count,MATERIALS,GROUPS,ORIGINS
from width_score import describe


class Tables(unittest.TestCase):
    def test_certificates(self):
        lines,prior = [],{}
        entries = [((-1,),'win','win'),((1,-4),'loss','win'),
                   ((1,-2),'loss','tie'),((),'tie','tie')]
        for m in MATERIALS:
            for x,y in ORIGINS:
                p,a,b = entries[x]
                prior[m,(x,y),'Original'] = [a,a,b,b]
                for g in GROUPS:
                    lines.append(' '.join(map(str,(m,x,y,g,a,a,b,b,*describe(p)))))
        records = parse(lines,prior)
        self.assertTrue(verdict(records))
        for line in count(records):
            self.assertEqual(line[2:],(8,8,8,4,0,0,8,4))
        for old,new in [('1 1 -','0 1 -'),('1/2:1/2:1','1/2:1/2:2'),
                        ('win win win win','win tie win win')]:
            with self.assertRaises(AssertionError):
                parse([s.replace(old,new) for s in lines],prior)


if __name__=='__main__':
    unittest.main()
