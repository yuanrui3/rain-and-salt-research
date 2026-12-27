"""Check the published signs, decompositions and rounded table."""
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent


def number(x):
    return f'{x*10**6:.2f}'.replace('-', '−')


def verify(text, lines):
    labels = {'WeatherFlag':'Weather and order', 'Combined':'Also frost', 'Replay':'Replay'}
    changes = []
    keys = set()
    for line in lines[1:]:
        step,group,mode,*values = line.split()
        keys.add((step,group,mode))
        a,d,p,g,f,da,fd,pa,ga,extra = map(D,values[:10])
        low,tie,high = map(int,values[10:13])
        assert low+tie+high==512 and min(low,tie,high)>=0
        lo,hi = map(D,values[13:15])
        assert lo<=d<=hi and lo<=f<=hi
        for val,calc in zip([da,fd,pa,ga,extra],[d-a,f-d,p-a,g-a,f-p-g+a],strict=True):
            assert abs(val-calc)<=D('3e-12')
        assert (lo>D('1e-10') if mode=='Replay' else lo< -D('1e-10') and hi>D('1e-10'))
        assert min(map(abs,[a,d,f]))>D('1e-10') and d*f>0
        assert list(map(int,values[15:]))==[1 if a>0 else -1,1 if f>0 else -1,int(mode=='Replay')]
        if a*f<0:
            assert a>0
            changes.append((step,group,mode))
        row = [step+' s',group.title(),labels[mode],number(a),number(d),number(f)]
        assert '| '+' | '.join(row)+' |' in text, row
        if (step,group,mode)==('2','plane','WeatherFlag'):
            for val in (da,fd,pa,ga,extra):
                assert number(val) in text.split('For example,')[1]
    assert len(keys)==len(lines)-1==12
    assert changes==[(s,'plane','WeatherFlag') for s in ('2','10')]


if __name__=='__main__':
    verify((HERE/'FullCross.md').read_text(),(HERE/'full_cross.txt').read_text().splitlines())
    print('PASS assignment table, signs and decomposition')
