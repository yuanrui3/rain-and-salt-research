"""Cross-check summaries against the stored measurements and original archive."""
import unittest
from pathlib import Path
from pad_report import report


def check(lines,text,baseline):
    original = {}
    for line in baseline:
        p = line.split()
        if p[:3]==['light','8','analytic'] and p[3] in ('Linear','Chart'):
            original[tuple(p[4:8]),p[3]] = float(p[-1])
    failed = [set(),set()]
    count = 0
    for line in lines:
        p = line.split()
        if p[0]!='contrast':
            continue
        key = tuple(p[1:5])
        for m,j in [('Linear',5),('Chart',6)]:
            assert abs(float(p[j])-original.pop((key,m)))<=1e-12
        count += 1
        for idx,j in enumerate((8,12)):
            if p[j]!='win':
                failed[idx].add(key[:2])
    assert not original and count==64
    # These sets contain failures, so the symmetric difference is unchanged.
    assert f'**{len(failed[0]^failed[1])} of 16 placements changed' in text
    assert f'four wins at {16-len(failed[0])} placements' in text
    assert f'four wins at {16-len(failed[1])}.' in text
    assert report(lines)==text


class Archive(unittest.TestCase):
    def test_report(self):
        root = Path(__file__).resolve().parent
        check((root/'pad.txt').read_text().splitlines(),(root/'PadResults.md').read_text(),
              (root/'block.txt').read_text().splitlines())


if __name__=='__main__':
    unittest.main()
