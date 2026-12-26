"""Cross-check article and guide against the complete fixed-partition results."""
from pathlib import Path
from check_median_report import check,tables

ROOT = Path(__file__).resolve().parents[1]


def phrases(text,prior):
    check(text,prior)
    if 'No decisions.' in text:
        line, = [s for s in text.splitlines() if s.startswith('First unresolved midpoint')]
        return [line.split(' Indices')[0]],['The midpoint could not be certified.']
    rows1,dec1,rows2,dec2 = tables(text)
    body = []
    guide = []
    for label,rows,decisions in [('Normal',rows1,dec1),('Roughness',rows2,dec2)]:
        peak,rms = next((x,y) for t,k,x,y in rows if t=='All' and k=='Median heat')
        body.append(f'{label} error had a peak of {peak} and a pooled RMS of {rms}.')
    names = {'Equal blend':'the equal blend','Four bits':'the four-bit display',
             'Fine heat':'the finer single-state table'}
    def summary(which,decisions):
        tags = [names[k] for k,answer in decisions if answer=='yes']
        intro = f'For {which}, '
        if not tags:
            return intro+'no comparison showed a qualifying improvement.'
        if len(tags)==1:
            return intro+'the median beat only '+tags[0]+'.'
        if len(tags)==2:
            return intro+'the median beat '+tags[0]+' and '+tags[1]+'.'
        return intro+'the median beat all three controls.'
    for nameset,decisions in [('normals',dec1),('roughness',dec2)]:
        guide.append(summary(nameset,decisions))
        for k,answer in decisions:
            if answer=='unresolved':
                guide.append(f'The {nameset} comparison with {names[k]} was unresolved.')
    return body,guide


def verify(text,prior,paper,guide):
    p,g = phrases(text,prior)
    for source,title,expected in [(paper,'**One heat on the same partition.**',p),
                                  (guide,'**What changes if we restore one heat?**',g)]:
        assert source.count(title)==1
        paragraph = source.split(title)[1].split('\n\n',1)[0]
        for item in expected:
            assert paragraph.count(item)==1


if __name__=='__main__':
    verify((ROOT/'median-replay/Results.md').read_text(),(ROOT/'return-risk/Results.md').read_text(),
           (ROOT/'PAPER.md').read_text(),(ROOT/'normal-geometry/RestartGuide.md').read_text())
    print('PASS displayed peak, RMS and each matched comparison')
