import unittest
from lattice_table import table


class Record(unittest.TestCase):
    def test_examples(self):
        records = """sample original fixed overall tuples steps error reverse_fixed reverse_overall reverse_tuples reverse_steps
S1 0 yes yes 1 2 0 yes yes 1 3
S2 1/80 no yes 2 5 1/100 no yes 2 4
S3 1/80 no unknown 3 100000 - no no 5 6
"""
        archive = """direct
1 S1 feasible tight 22 0 pass
1 S2 feasible original 22 1/80 fail
1 S3 feasible original 22 1/80 fail
"""
        self.assertEqual(len(table(records,archive).splitlines()),8)
        for old,new in [('1/100','1/99'),('1/80','1/81'),('100000','99999'),
                        ('yes 2 4','yes 3 4'),('yes 2 4','no 2 4')]:
            with self.assertRaises(AssertionError):
                table(records.replace(old,new),archive)


if __name__=='__main__':
    unittest.main()
