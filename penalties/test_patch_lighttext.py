"""Check the reported paired results against the two lighting studies."""
from pathlib import Path


def verify(paper,root):
    title = '**A smaller byte error did not guarantee a smaller highlight error.**'
    assert paper.count(title)==1
    text = paper.split(title)[1].split('**Allowing one mismatch.**')[0]
    assert 'one synthetic input triple' in text and 'same output format' in text
    assert 'when both normals and roughness varied' in text
    assert '33 light directions' in text and '16 registered sites and four phases' in text
    assert 'penalties/PatchDisk.md' in text and 'penalties/PatchLight.md' in text
    def rows(name):
        return [s.split() for s in (root/f'patch-{name}.txt').read_text().splitlines()]
    guard = rows('guard')
    assert [r[3:7] for r in guard if r[0]=='11036']==[
        ['255','33','255','35'],['255','33','255','34']]
    assert 'two levels to one' in text
    joint = {(r[0],r[1]):r[3:] for r in rows('light') if r[2]=='both'}
    total = 16*4*33
    peaks = set()
    for mode in ('neural','reference'):
        assert list(map(int,joint[mode,'float'][4:7]))==[0,0,total]
        r = joint[mode,'packed']
        peaks.update(map(float,(r[1],r[3])))
        loss,tie,win = map(int,r[4:7])
        assert loss+tie+win==total
        if mode=='neural':
            assert loss==0 and f'improved in {win:,} of {total:,} comparisons and tied in the rest' in text
        else:
            assert f'improved in {win:,}, tied in {tie:,} and worsened in {loss:,}' in text
    assert len(peaks)==1 and 'left the peak error unchanged' in text
    data = {r[0]:list(map(float,r[1:])) for r in rows('disk')}
    assert abs(data['0'][2]-peaks.pop())<1e-8
    assert '5° radius' in text and 'before exposure and display mapping' in text
    assert f"from {data['0'][2]:.3f} to {data['5'][2]:.3f}" in text
    assert f"instead gave {data['5'][3]:.3f}" in text


if __name__=='__main__':
    root = Path(__file__).resolve().parent
    paper = (root.parent/'PAPER.md').read_text()
    verify(paper,root)
    for phrase in ('759','1,221','0.051','0.624','one synthetic input triple'):
        try:
            verify(paper.replace(phrase,'?'),root)
        except AssertionError:
            continue
        raise AssertionError(phrase)
