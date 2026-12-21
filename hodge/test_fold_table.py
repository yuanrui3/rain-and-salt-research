"""Invented records with simultaneous wins, ties and losses."""
from itertools import product
import unittest
from fold_table import SPATIAL,MODES,TIMES,parse,table


def complete():
    data = ['time material spatial grid mode independent three four deflate tag3 tag4']
    variants = {3:'70 65 60 50 2000 3000',7:'80 81 81 81 0000 0000',
                8:'480 480 480 480 raw raw',10:'121 120 111 124 1011 3011'}
    for t,m,s,g,k in product(TIMES,['analytic','table','neural'],SPATIAL,['out','in'],MODES):
        data.append(f"{t} {m} {s} {g} {k} "+variants.get(t,variants[7]))
    return data


class FoldTable(unittest.TestCase):
    def test_report(self):
        raw = complete()
        values,tables = table(parse(raw))
        self.assertEqual(values,(4,1904,1920,751,746,732,735,19,14,3,'2/1/1','2/2/0',
                                 '1/2/1','8/3/1',1,'8/2/0/2',1))
        self.assertEqual([len(t.splitlines()) for t in tables],[11,34,34,34])
        for change in ('81 82','81 79','81 80','81 480'):
            with self.assertRaises(AssertionError):
                parse(raw[:1]+[raw[1].replace('81 81',change,1)]+raw[2:])
        for bad in (raw[:-1],raw+raw[-1:]):
            with self.assertRaises(AssertionError):
                parse(bad)


if __name__=='__main__':
    unittest.main()
