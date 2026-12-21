"""Compare every displayed cell and primary statement with the checked archive."""
from pathlib import Path
from audit_rounded import validate
from resolution_table import table, summary

HERE = Path(__file__).resolve().parent


def run():
    text = (HERE/'ResolutionResults.md').read_text()
    cases = validate((HERE/'rounded.txt').read_text())
    assert table(cases) in text and len(cases) == 45
    assert cases[4, 12][2] == {'bracket/8/9/3'}
    assert cases[16, 12][2] == {'bracket/8/9/3', 'bracket/9/10/2', 'censored/12'}
    assert cases[16, 11][2] == {'bracket/8/9/2', 'censored/11'}
    assert list(summary(cases).values()) == [(9, 0, 0)]*4+[(7, 2, 0)]
    assert 'all 45 comparisons' in text and 'two ambiguous matches' in text
    assert all(a == b and 'never' not in c for a, b, c in cases.values())
    print('PASS primary bracket, 45 cells, matching decisions and ambiguous sets')


if __name__ == '__main__':
    run()
