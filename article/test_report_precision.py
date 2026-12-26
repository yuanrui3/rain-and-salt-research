"""Inject one altered value in memory per report, keeping the files intact."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from reproduce import compare_lines


def test():
    for path, old, new in [
        ('contact/CohortResults.md', '+0.000000539893', '-0.000000539893'),
        ('materials/CrossResults.md', '-0.000076996025', '-0.000075996025'),
        ('coverage/SwitchResults.md', '+7.22183629', '+7.22184629'),
        ('coverage/PairResults.md', '1 of 164 pairs', '0 of 164 pairs'),
    ]:
        text = (root/path).read_text()
        assert old in text
        compare_lines(text, text, path)
        try:
            compare_lines(text.replace(old, new, 1), text, path)
        except (ValueError, AssertionError) as exc:
            assert path in str(exc)
        else:
            raise AssertionError(f'Undetected change in {path}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
