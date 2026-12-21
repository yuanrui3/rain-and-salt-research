"""Check density and boundary overhead by enumerating sample addresses."""
from pathlib import Path
from report import parse

HERE = Path(__file__).resolve().parent


def atlas(side, border):
    # Include every border texel. The atlas has no gap between rectangles.
    w,h = 17+2*border,13+2*border
    owners = {}
    for x in range(side*w):
        for y in range(side*h):
            owners.setdefault((x//4,y//4),set()).add((x//w,y//h))
    return divmod(16*len(owners),side**2), any(len(group)>1 for group in owners.values())


def check():
    assert atlas(1,0)==((320,0),False)
    for n in (4,8,12):
        assert atlas(n,0)==((221,0),True) and atlas(n,1)==((285,0),True)
    e = sum((i<16)+(j<12) for i in range(17) for j in range(13))
    full = 17*13*2
    assert (e,full,full-e)==(412,442,30)
    assert 4*e//8+8==214 and 4*full//8+8==229
    data = (HERE/'scores.txt').read_text()
    assert len(parse(data))==54
    for name in ('Direct','Cosine','Split'):
        sizes = [int(row.split()[1]) for row in data.splitlines() if row.split()[0]==name]
        assert sizes == [214]*54
    text = (HERE/'Storage.md').read_text(encoding='utf8')
    rows = [s.split('|')[2].strip() for s in text.splitlines() if s.startswith('| ')][1:]
    assert rows==['214','229','320','221','285']
    assert '106 bytes' in text and 320-214==106
    assert 'seven bytes' in text and 221-214==7
    assert 'eight bytes **larger**' in text and 229-221==8
    print('PASS 162 stream sizes, seven atlas layouts and five storage rows')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check()
