"""Rebuild two tables and qualifications from both sets of summaries."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def verify(order, lookup, report, appendix):
    names = [line.split()[1] for line in (HERE/'inputs.txt').read_text().splitlines()]
    assert len(order)==72 and len(lookup)==12 and len(names)==6
    tables = [[cell.strip() for cell in row.split('|')[1:-1]]
              for row in report.splitlines() if row.startswith('| ') and not row.startswith('| File')]
    assert len(tables)==12
    peaks, repeated = [], []
    for j,name in enumerate(names):
        label = name[:-4]
        size = [52,52,63,63,58,58][j]
        peak = [size-2]
        flags = []
        for k,tag in enumerate(('first','common')):
            idx = j*2+k
            group = lookup[idx].split()
            assert group[:2] == [name,tag]
            count,tied,a,b,c,free,line = map(int,group[2:])
            assert count*2 == tied
            assert [a,b,c] == ([1,1,1] if j==5 else [0,0,1] if j==4 and not k else [0,0,0])
            assert free==line==int(a+b+c==0)
            flags.append('Fits' if line else 'Fails')
            if k==0:
                repeated.append(tied)
            else:
                assert tied==repeated[-1]
            for i,mode in enumerate(('up','down','peak','valley','temp_up','temp_down')):
                fields = order[6*idx+i].split()
                assert fields[:5]==[name,tag,str(size),str(size-count),mode]
                trials,sep,joint=map(int,fields[5:])
                assert trials==(size-2 if mode in ('peak','valley') else 1)
                if mode=='peak':
                    assert 0<joint<=sep<=trials
                    peak += [sep,joint]
                else:
                    assert sep==joint==0
        assert peak[1]<=peak[3] and peak[2]<=peak[4] and peak[3]==peak[4]
        assert tables[j]==[label,*map(str,peak)]
        assert tables[j+6]==[label,f'{size-count} / {size}',str(tied),*flags]
        peaks.append(peak)
    assert list(map(sum,zip(*peaks)))==[334,60,31,76,76]
    assert sum(repeated)==8 and repeated.count(0)==3
    for text in ('334 possible peak labels','admitted 60','retained 31','other 29',
                 'same 76 labels','Only eight visits','no per-visit column for thickness'):
        assert text in report
    for text in ('31 of the 60','same 76','eight of 346','cannot establish'):
        assert text in appendix


def main():
    order,lookup = [(HERE/f).read_text().splitlines()[1:] for f in ('order.txt','temperature.txt')]
    report=(HERE/'OrderResults.md').read_text()
    appendix, = [s for s in (HERE.parent/'Appendices.md').read_text().splitlines()
                 if '(frost-line/OrderResults.md)' in s]
    verify(order,lookup,report,appendix)
    paper = HERE.parent/'PAPER.md'
    if not paper.exists():
        paper = HERE.parent/'Manuscript.md'
    section, = [s for s in paper.read_text().splitlines() if '(frost-line/OrderResults.md)' in s]
    assert 'eight of 346 visits' in section and 'both tested allowances' in section
    assert 'cannot determine whether the blend tracked thickness' in section
    for fault in [(order[:-1],lookup,report,appendix),(order,lookup[::-1],report,appendix),
                  (order,lookup,report.replace('Fits','Fails'),appendix),
                  (order,lookup,report.replace('retained 31','retained 32'),appendix),
                  (order,lookup,report,appendix.replace('346','347'))]:
        try:
            verify(*fault)
        except AssertionError:
            continue
        raise AssertionError('corruption passed')
    print('PASS 72 order rows, 12 lookup rows, both tables and five rejected edits')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
