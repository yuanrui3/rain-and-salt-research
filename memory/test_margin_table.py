import unittest
from margin_table import verify,format_table
from margin_score import run


class Tables(unittest.TestCase):
    def test_chain(self):
        from margin_table import collisions,F
        sample = [((0,0),(1,1))]
        values = [F(0),F(1,2),F(1)]
        self.assertEqual(collisions(values,sample,F(1,4),False),0)
        self.assertEqual(collisions(values,sample,F(1,4),True),2)
        self.assertEqual(collisions(values,sample,F(3,10),False),2)

    def test_rounded(self):
        z = [((i/32,)*2,((i+1)/32,)*2) for i in range(30)]
        z += [((0.,v),(30/32,30/32)) for v in (.03125,.0625)]
        z += [z[0]]*(512-len(z))
        path = ['31 30 2 2 3 2 '+','.join(map(str,range(1,31)))]
        lines = list(run(z,path))
        verify(z,path,lines)
        self.assertEqual(format_table(lines).count('1.56250000e-02 | 6 | pass'),4)
        for a,b in [('1/64','1/32'),(' 6 ',' 5 '),(' 2 30',' 2 29'),
                    (' 1 2 30',' 0 2 30'),('1,2,3','1,2,2'),('infeasible','2')]:
            with self.assertRaises(AssertionError):
                verify(z,path,[s.replace(a,b) for s in lines])


if __name__=='__main__':
    unittest.main()
