"""Verify every displayed row, primary verdict and layout matrix."""
from block_table import HERE,parse,markdown
from block_baseline import primary
from block_controls import summary
from test_block_figure import check


def verify(lines,joined,svg,report):
    parsed = parse(lines)
    passed,detail,full = markdown(parsed)
    for fragment in (detail,full,primary(joined),summary(parsed)):
        assert report.count(fragment)==1
    assert len([row for row in report.splitlines() if row.startswith('|')])==51
    assert report.count('The primary test passed.')==int((0,0) in passed)
    assert report.count('The primary test failed.')==int((0,0) not in passed)
    assert f'{len(passed)} of 16 layouts' in report
    assert report.count('The robustness test passed.')==int(len(passed)==16)
    assert report.count('The robustness test failed.')==int(len(passed)!=16)
    for word in 'TITLE FINDING DETAIL INTERPRETATION BASELINE ALLCASES CONTROLS'.split():
        assert word not in report
    check(lines,svg)


if __name__=='__main__':
    def read(name):
        return (HERE/name).read_text()
    verify(read('block.txt').splitlines(),read('block_baseline.txt').splitlines(),
           read('block.svg'),read('BlockResults.md'))
    print('PASS four tables, 64 layout cells and two decisions')
