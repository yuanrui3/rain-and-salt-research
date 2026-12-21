"""Check every archived decision and tie published counts to the two supports."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check(full, subset, report, appendix):
    assert len(full)==len(subset)==24
    table = [s.split('|')[1:-1] for s in report.splitlines() if s.startswith('| ')][1:]
    assert len(table)==6
    files = [s.split()[1] for s in (HERE/'inputs.txt').read_text().splitlines()]
    total = retained = 0
    assert len(set(files))==len(files)==6
    for i,(name,row) in enumerate(zip(files,table,strict=True)):
        k = i*4
        pos, zero = map(int,subset[k].split()[1:3])
        assert (pos,zero)==[(41,11),(51,12),(51,7)][i//2]
        total += pos+zero
        retained += pos
        joint = []
        for j,level in enumerate(('0','1/2','1','2')):
            a,b = full[k+j].split(),subset[k+j].split()
            assert a == [name,str(pos+zero),level,'0','0','0','0']
            assert b[:5] == [name,str(pos),str(zero),'3',level]
            expected = '0000' if j==0 else '1010' if j==1 and i<2 else '1111'
            assert b[5:]==list(expected)
            joint.append('Yes' if b[-1]=='1' else 'No')
        assert [v.strip() for v in row]==[name[:-4],str(pos),str(zero),*joint]
    for document in (report,appendix):
        assert f'{retained} of {total}' in document
    for claim in ('all 18 two-band projections','none of the 96 tests passed',
                  'the 450 and 750 nm pair','all 72 two-band problems'):
        assert claim in report


def run():
    def lines(name):
        return (HERE/name).read_text(encoding='utf8').splitlines()
    full,subset = lines('results.txt')[1:],lines('spread.txt')[1:]
    report = (HERE/'Results.md').read_text(encoding='utf8')
    appendix, = [s for s in lines('../Appendices.md') if '(frost-line/Results.md)' in s]
    check(full,subset,report,appendix)
    for args in [(full[:-1],subset,report,appendix),
                 (full,subset[::-1],report,appendix),
                 (full,subset,report.replace('Yes','No'),appendix),
                 (full,subset,report,appendix.replace('286','287'))]:
        try:
            check(*args)
        except AssertionError:
            continue
        raise AssertionError('corrupt evidence passed')
    print('PASS 192 decisions, six source rows and four rejected edits')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
