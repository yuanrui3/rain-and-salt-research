"""Verify the article's sign comparisons against the two different sets of lights."""
from local_figure import draw,panel_data
from local_table import HERE,report,validate,recover_controls


def main():
    archive = (HERE/'local.txt').read_text()
    controls = recover_controls()
    results = validate(archive,*controls)
    note = (HERE/'LocalResults.md').read_text()
    assert note.count(report(results))==1 and note.count('\n|')==6
    assert all(a<=b<0<c<=d and status=='mixed' for a,b,c,d,status in results.values())
    common = [r.split()[1] for r in (HERE/'fixed.txt').read_text().splitlines()
              if r.startswith('decision ')]
    assert common==['positive']*3+['mixed']
    a,b,c,d,_ = results['byte','all']
    assert c>15000*(-a) and '15,000' in note
    assert (HERE/'local.svg').read_text()==draw(panel_data(archive,controls))+'\n'
    print('PASS four signed intervals, prior rankings, scale comparison and light fields')


if __name__=='__main__':
    main()
