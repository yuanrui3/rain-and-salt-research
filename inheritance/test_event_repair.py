"""Replay wet and dry in chronological order separately for each history."""
import numpy as np
import event_repair as er


def oracle(z,e,f,c,target,result):
    for parity in (0,1):
        branch = slice(parity,None,2)
        # Use the wet-first source as the event catalogue for both histories.
        blocks = dict(zip('PWDS',e[::2,:4].transpose(1,0,2),strict=True))
        order = 'PDW' if parity else 'PWD'
        def advance(state,event,step):
            return er.rollout.advance(state,event.copy(),step)
        def equal(state,expected):
            assert state.shape==expected.shape==(164,2)
            np.testing.assert_allclose(state,expected,atol=1e-10,rtol=0,equal_nan=False)
        initial = z[branch].copy()
        ref = initial.copy()
        for name in order+'S':
            ref = advance(ref,blocks[name],f)
        equal(ref,target[branch])
        for mask in range(16):
            chosen = {name for index,name in enumerate('SDWP') if f'{mask:04b}'[index]=='1'}
            state = initial.copy()
            for name in order:
                state = advance(state,blocks[name],f if name in chosen else c)
            dt = f if 'S' in chosen else c
            end = blocks['S'][:,2]
            for j,cut in enumerate((np.full_like(end,480),end-480)):
                y = state.copy()
                for seconds in (cut,end-cut):
                    event = blocks['S'].copy()
                    event[:,2] = seconds
                    y = advance(y,event,dt)
                equal(y,result[mask][j,branch])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    from contextlib import redirect_stdout
    from io import StringIO
    from pathlib import Path
    buf = StringIO()
    with redirect_stdout(buf):
        er.run(oracle)
    report = Path(__file__).with_name('EventRepair.md').read_text()
    settings = ['10 s / 1 h','2 s / 1 h','Continuous / 1 h','10 s / 60 s']
    assert '| Finer events | '+' | '.join(settings)+' |' in report.splitlines()
    table = [list(map(str.strip,line.strip('|').split('|')))
             for line in report.splitlines()
             if line.startswith('| ') and not line.startswith('| Fine')]
    assert len(table)==32
    lines = buf.getvalue().splitlines()
    assert len(lines)==20
    for j,steps in enumerate(('10 3600','2 3600','0 3600','10 60')):
        assert all(line.startswith(steps+' ') for line in lines[5*j:5*j+5])
        values = list(map(float,lines[5*j].split()[3:]))
        assert len(values)==16
        if j==0:
            for i,k in ((0,4),(0,1),(0,7),(0,2),(13,15)):
                assert f'{1000*(values[i]-values[k]):.3f} µm' in report
        for mask,v in enumerate(values):
            name = ''.join(a for a,b in zip('PWDS',(1,2,4,8)) if mask&b) or 'None'
            assert table[16+mask][0]==name
            assert abs(float(table[16+mask][j+1])/1000-v)<5.01e-10
        data = []
        for i in range(4):
            terms = lines[5*j+i+1].split()
            row = table[4*j+i]
            assert row[0]==settings[j]
            assert terms[2]==row[1]=='PWDS'[i]
            vals = np.array(terms[3:],float)
            np.testing.assert_allclose(vals,np.array(row[2:],float)/1000,atol=5.01e-10,rtol=0)
            data.append(vals)
        if j==3:
            assert data[0][0]>1e-9 and max(row[0] for row in data[1:])< -1e-9
        for col in (0,1):
            ranking = sorted((a[col],i) for i,a in enumerate(data))
            assert ranking[-1][0]>max(0,ranking[-2][0])+1e-9
            assert ranking[-1][1]==(2 if j<3 else col)
        for i,(_,_,lo,hi) in enumerate(data):
            assert hi>1e-9 and (lo>1e-9 if i==(2 if j<3 else 0) else lo< -1e-9)
    print(buf.getvalue(),end='')
