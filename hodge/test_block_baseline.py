"""Use invented rows to check group order and agreement on uncompressed signals."""
from block_baseline import joined,primary,CASES,MODES,GROUPS
from block_table import parse
from test_block_table import fixture
import unittest


class Join(unittest.TestCase):
    def test_control(self):
        normal,light,lines = ['header'],[],[]
        for t,m in CASES:
            lines.extend(s.replace('8 analytic',f'{t} {m}') for s in fixture())
            for mode in MODES:
                normal.append(f'{t} {m} Split out {mode} 476 ok 0 .08 .1 0 0 0')
                for j,(w,g) in enumerate(GROUPS):
                    light.append(f'score {t} {m} {mode} {w} {g} .2 .1 .0{j}')
        result = parse(lines)
        rows = list(joined(result,normal,light))
        self.assertEqual(len(rows),451)
        self.assertEqual(primary(rows).count('0.00000000 | 10.00000000 | 20.00000000 | 30.00000000'),3)
        with self.assertRaises(AssertionError):
            list(joined(result,normal,[x.replace('.2 .1','.4 .1') for x in light]))


if __name__=='__main__':
    unittest.main()
