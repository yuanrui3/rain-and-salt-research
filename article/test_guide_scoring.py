"""Read the three comparisons separately to guard against mixing their targets."""
from decimal import Decimal as D
from pathlib import Path

def one(data, *keys):
    n=len(keys)
    row,=[r[n:] for r in data if tuple(r[:n])==keys]
    return row

def claims(root):
    def data(path):
        return [s.split() for s in (root/path).read_text().splitlines()]
    bridge=data('article/reader-bridge.txt')
    a,b=[list(map(D,one(bridge,'0','10','fixed',source))) for source in ('reference','neural')]
    assert a[0]==b[0] and 0<b[2]<a[2]/2
    yield 'we held the forecast and its coverage fixed'
    yield 'Switching only the reference material from analytic to neural'
    yield f'mean error in normal contrast from {a[2]*10**6:.2f} to {b[2]*10**6:.2f} millionths'
    yield 'The ice forecast stayed identical.'
    outside=data('article/reader-outside.txt')
    lo,hi=map(D,one(outside,'12','normal'))
    assert 0<lo<hi<100 and f'{lo:.2f}'==f'{hi:.2f}'
    row=one(data('footprint/foot-boundary.txt'),'12')
    assert row[2:6]==['56','17','0','148']
    yield 'At 12 seconds in a [separate order comparison](ReaderAction.md)'
    yield f'{row[3]} sites carried film only when the wash came first'
    yield f'excluded {lo:.2f}% of the summed normal distances'
    yield 'It measures neither prediction error nor visibility.'
    witness=data('support/join-witness.txt')
    late=one(witness,'roughness')
    bounds=one(data('support/join-bounds.txt'),'roughness','step+mm')
    assert late[:2]==[bounds[1],bounds[2]]
    assert one(witness,'mm')==['0','0','110']
    assert witness[5]==['early_x','early_y','late_x','late_y']
    counts=one(data('support/results.txt'),'roughness')[-3:]
    assert counts==['0','41','69']
    yield f'From 8 to 10 seconds, roughness contrast fell at {counts[1]} of {sum(map(int,counts))} retained sites and rose at none.'
    yield f'[{len(witness)-6} late observations to adjacent sites](../support/JoinBounds.md)'
    yield f'{late[0]} increases and {late[1]} decreases without changing the mean or any absolute thickness contrast'
    yield 'The assignment was chosen to maximize increases.'
    pilot=(root/'contact/PilotResults.md').read_text()
    for event,phase,phrase in [('First sustained clearance','pre-step','Sustained clearance began at tick'),
                               ('Trace eviction','post-event','The smaller queue dropped its record at tick'),
                               ('Last observation','post-update','The model explicitly retained the indentation through tick')]:
        entries=[line.split('|')[2].strip() for line in pilot.splitlines() if line.startswith('| '+event+' |')]
        point,=entries
        tick,observed=point.split(', ')
        assert observed==phase
        yield f'{phrase} {tick}.'
    assert 'One millisecond separated successive ticks.' in pilot and 'No image was rendered' in pilot
    yield 'Each tick lasted one millisecond. No image was rendered.'

def verify(root):
    text=(root/'article/Evidence.md').read_text()
    tokens=list(claims(root))
    for phrase in tokens:
        assert text.count(phrase)==1,phrase
    print('PASS',len(tokens),'guide claims from separate comparisons')

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    verify(Path(__file__).resolve().parents[1])
