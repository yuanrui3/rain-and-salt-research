"""Compare numerical sentences with the pooled rows and qualification decisions."""
from pathlib import Path
from decimal import Decimal as D
from check_risk_report import parse,check

ROOT = Path(__file__).resolve().parents[1]


def minimum(rows,column):
    for width,*answers in rows:
        if answers[column]=='yes':
            return width+' bit'+('' if width=='1' else 's')
        if answers[column]=='unresolved':
            return 'unresolved'
        assert answers[column]=='no'
    return 'none'


def three(a,b,c):
    return f'{a}, {b} and {c}'


def phrases(report):
    check(report)
    cost,norm,nq,rough,rq = parse(report)
    sizes = three(*(f'{int(r[2]):,}' for r in cost[1:4]))
    paper = [f'The 1-, 4- and 8-bit layouts used {sizes} shared bytes respectively.']
    guide = []
    for label,data,decisions in [('Normal',norm,nq),('Roughness',rough,rq)]:
        pooled = {name:y for temp,name,x,y in data if temp=='All'}
        middle = D(pooled['Midpoint'])
        four = D(pooled['Bit 4'])
        physical = D(pooled['One heat'])
        if min(middle,four,physical)<=0:
            raise ValueError('Undefined percentage or ratio')
        # Require stable rounding throughout the twelve-place display bins.
        delta = D('5e-13')
        stats = set()
        for d in (-delta,delta):
            saving = 100*(1-(four+d)/(middle-d))
            ratio = (four+d)/(physical-d)
            stats.add(f'{label} RMS fell by {saving:.1f}% but remained {ratio:.2f} times the single-heat error.')
        assert len(stats)==1
        paper.append(stats.pop())
        assert minimum(decisions,0)=='1 bit' and minimum(decisions,1)=='none'
        assert all(row[2]=='no' for row in decisions)
        assert all(D(pooled['Bit '+k])>physical for k in ('1','4','8'))
    guide = ['One bit per changed observation improved both averages over equal weights.',
             'No tested width beat the single-heat table on average in either channel.']
    return paper,guide


def verify(report,paper,guide):
    p,g = phrases(report)
    for source,marker,target in [(paper,'**Average error at a fixed peak.',p),
                                 (guide,'**Are extra weights worth storing?',g)]:
        assert source.count(marker)==1
        section = source.split(marker)[1].split('\n\n',1)[0]
        for item in target:
            assert section.count(item)==1


if __name__=='__main__':
    verify((ROOT/'return-risk/Results.md').read_text(),(ROOT/'PAPER.md').read_text(),
           (ROOT/'normal-geometry/RestartGuide.md').read_text())
    print('PASS shared sizes, channel RMS and minimum widths in the paper and guide')
