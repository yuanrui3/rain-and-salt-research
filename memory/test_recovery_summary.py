from recovery_report import parse,report,audit
import unittest


class Report(unittest.TestCase):
    def test_cuts(self):
        # On both steps the fixed table divides at 1/2. Its lost pair
        # (0, 1/4) is separable. The two equal readings remain merged.
        nights = [((0,0),(.25,.25)),((.75,.75),(.75,.75))]
        endpoints = [[((0,.5),(0,0)),((1,1),(1,.75))]]*2
        lines = ['table 1 2 1 16 16384','changes 0 0 0']
        for s in ('2','10'):
            lines.extend([s+' grid 1 .0625 0 0',s+' extra 1 .125 .01 .02',
                          s+' fixed 2 .1875 .01 .02'])
        lines.append('decision pass')
        result = parse(lines)
        audit(nights,endpoints,[2],result)
        self.assertIn('**passed**',report(result))
        for old,new in [('decision pass','decision fail'),('16384','60000'),
                        ('.1875','.22'),('16 16384','14 16384'),('changes 0','changes 2')]:
            with self.assertRaises(AssertionError):
                audit(nights,endpoints,[2],parse([s.replace(old,new) for s in lines]))
        self.assertIn('**failed**',report(parse([s.replace('.02','0').replace('pass','fail')
                                                  for s in lines])))


if __name__=='__main__':
    unittest.main()
