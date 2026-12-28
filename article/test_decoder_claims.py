"""Read the numerical reports behind the clock and template examples."""
from pathlib import Path
from fractions import Fraction as F
from math import gcd

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    return [s.split() for s in (ROOT/(name+'.txt')).read_text().splitlines()]


def get(table,*prefix):
    value, = [r[len(prefix):] for r in table if tuple(r[:len(prefix)])==prefix]
    return value


def verify(paper,reader):
    point = rows('staf/ring-decode')
    box = rows('staf/ring-box-decode')
    for n in ('4','5'):
        for a in 'RN':
            for b in 'RN':
                r = get(point,n,a,b)
                assert r[-2:]==['0','0']
                assert sum(map(int,r[3:6]))==96
                v = get(box,n,a,b)
                assert v[5]=='0' and (v[4]=='0')==(a==b)
                if a==b:
                    assert v[3:7]==['96','0','0','16']
    assert get(point,'4','R','R')[5]=='0'
    wrong = int(get(point,'5','R','R')[5])
    assert f'{wrong} of 96 reference panels with five lights, compared with none under four' in paper
    assert f'**{wrong} of 96 panels**' in reader
    assert get(box,'5','R','N')[4]=='24' and '24 of 96 reference panels can still tie' in reader
    assert get(rows('staf/ring-shared-lamp'),'R','R')[-3:]==['8','0','6']
    assert 'reversed eight at once' in paper
    assert get(rows('staf/ring-sparse'),'R','R','first','vertical')[:6]==['1','0','1','5','204','201']
    assert 'from 204 to 201' in paper
    assert 'any** shared gain from 0.95 to 1.05' in reader
    assert 'exactly one. All 16 surfaces separate' in reader
    assert 'article/ReadingMetadata.md' in paper

    bits = rows('heat-action/pulse-phase-bits')
    assert get(bits,'64','6')==['952','951','952','0']
    assert get(bits,'1','0')==['968','1760','1761','392']
    assert get(bits,'953','176')==['8']
    assert 176//gcd(953-88,176)==176 and 256%176
    assert 'one wrong timestamp out of 541 for every integer B from 952 onward' in paper
    assert 'raised that threshold to 1,761' in paper
    assert '64 equal offset intervals' in paper and 'multiple of 176 equal intervals' in paper
    assert '64 equal labels' in reader and 'only the 176-label partition' in reader
    # Verify the decisive 953 example directly, from each midpoint.
    switches = {(F(953*(2*i+1),176)-F(1,2))%1 for i in range(88)}
    assert all((s*176)%1==0 for s in switches)
    assert any((s*256)%1!=0 for s in switches)


if __name__=='__main__':
    paper = (ROOT/'PAPER.md').read_text()
    reader = (ROOT/'article/ReadingMetadata.md').read_text()
    verify(paper,reader)
    for source,before,after in [(0,'reversed eight at once','reversed six at once'),
                                (0,'from 204 to 201','from 201 to 204'),
                                (0,'raised that threshold to 1,761','raised that threshold to 952'),
                                (1,'only the 176-label partition','only the 256-label partition')]:
        docs = [paper,reader]
        docs[source] = docs[source].replace(before,after)
        try:
            verify(*docs)
        except AssertionError:
            continue
        raise AssertionError('changed claim accepted')
