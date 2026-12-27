"""Link the manuscript comparison to archived measurements."""
from pathlib import Path


def check():
    root = Path(__file__).resolve().parent
    paper = (root.parent/'PAPER.md').read_text()
    title = '**A correct picture can hide a wrong state.**'
    assert paper.count(title)==1
    body = paper.split(title)[1].split('**Allowing one mismatch.**')[0]
    def row(name,key):
        records = (root/f'patch-{name}.txt').read_text().splitlines()
        record, = [x for x in records if x.startswith(key+' ')]
        return record.split()[len(key.split()):]
    assert row('range','joint -1 -1 one_flag')==['2464','12','14']
    assert row('offset','joint')==['9417','14','9554','14']
    assert '12-bit depth index' in body and 'takes 14 bits' in body
    offsets = (root/'patch-offset.txt').read_text().splitlines()
    assert offsets[0].startswith('summary 0 thaw ')
    assert offsets[7].split()[:2]==['4','2883']
    assert 'four seconds later' in body and '2,883 depths' in body
    for step in (0,10):
        silent = row('silent',f'thaw {step}')
        assert silent[4]=='4' and max(map(float,silent[-2:]))<.5
    assert 'at most 4 µm' in body
    for m in ('neural','reference'):
        assert row('between','thaw 0 0.0 '+m)[2:]==['2','1','11036','10671','18','255','33','255','35']
    assert 'second 11,036' in body and '33 and 35' in body
    original = row('guard','original')
    revised = row('guard','minute')
    assert original[1:]==revised[1:4]==['12','99686','101064']
    assert f'{int(original[0]):,} to {int(revised[0]):,} representatives' in body
    assert f'{int(revised[3]):,} bytes against {int(row("guard","direct")[0]):,}' in body
    assert row('clocks','thaw 10 half')[-1]=='-178.000000000'
    assert row('clocks','thaw 10 matched')[:2]==['0.000000000','4494.000000000']
    assert '178 depth/event pairs' in body and '4,494 on average' in body


if __name__=='__main__':
    check()
