"""Keep the two-clock interpretation tied to the archived light and gate counts."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    light = {}
    for row in (HERE/'preview-light.txt').read_text().splitlines()[1:]:
        model,policy,frost,clock,rms,err,n = row.split()
        light[model,policy,frost,clock] = float(rms),float(err),int(n)
    assert len(light)==72
    for model in ('limit','coarse','learned'):
        for frost in ('byte','raw'):
            for clock in ('fixed','forward','reverse','average'):
                assert light[model,'read',frost,clock]==(0,0,0)
    assert light['learned','read','byte','FR'][2]==75
    assert light['learned','commit','byte','fixed'][2]==26
    assert light['coarse','commit','raw','fixed'][2]==0
    lines = [r.split() for r in (HERE/'preview-blend.txt').read_text().splitlines()]
    assert len(lines)==27
    for model,t,dx,df,closed,opened in lines[1:11]:
        assert int(closed)+int(opened)==int(df)
        if model=='coarse':
            assert [dx,df,closed,opened]==['6','6','6','0']
        else:
            assert opened=='185'
    score = {(mode,metric):float(rms) for mode,metric,rms,n in lines[12:]}
    for key in ('timing','average_raw','fixed_raw'):
        assert score['raw',key]<score['blend',key]<score['byte',key]
    text = (HERE.parent/'article/TimeGaps.md').read_text()
    assert '75 of 164 pairs' in text and 'all six lay outside' in text
    print('PASS two clocks, six masked branches and interpolation limits')


if __name__=='__main__':
    main()
