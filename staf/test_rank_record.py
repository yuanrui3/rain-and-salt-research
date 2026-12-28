"""Link projected record comparisons to their numerical controls."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(stem):
    return [s.split() for s in (HERE/('ring-'+stem+'.txt')).read_text().splitlines()]


def main():
    registered = rows('fault')
    shuffled = rows('matching')
    ranks = rows('ranks')
    labels = rows('unlabelled')
    pixels = rows('pixels-complete')
    paper = (HERE.parent/'PAPER.md').read_text()
    for n in ('4','5'):
        e, = [r[3:] for r in registered if r[:3]==['erasures',n,'site']]
        assert shuffled.count(['unmatched','A',*e])==2
        assert sum(int(x.split(':')[1]) for x in e)==576
        for name in ('A','B','C','swap'):
            assert shuffled.count(['overlap',name,'0','0','first','none'])==2
        assert ranks.count(['selected','2','saved',str(16*int(n)-2),'at','1:14','2:15'])==1
        assert ranks.count(['full','overlap','0','0'])==2
        for tag in ('top','sorted','registered'):
            r, = [a for a in labels if a[:2]==[n,tag]]
            assert (r[2],r[8])==(('0','1') if tag=='registered' else ('12','2'))
        assert pixels.count(['positions','6','6','optima','9','first']+
                            [str(i*int(n)+j) for i,j in [(0,3),(1,0),(1,2),(5,2),(10,1),(13,1)]])==1
    two, = [r for r in labels if r[:2]==['4','two']]
    assert two[2:6]==['68','8','8','2'] and two[-3:]==['2','17','3']
    for phrase in ('all 576 opposing pairs','68 ambiguous pairs out of 9,216',
                   '12 ambiguous pairs when sorted','six fixed site and lamp coordinates',
                   'chosen on the same examples','do not measure image compression'):
        assert phrase in paper
    print('PASS rank records, registered controls and paper comparison')


if __name__=='__main__':
    main()
