"""Independent checks on the printed decisions and the weighted loss summaries."""
from decimal import Decimal as D
from pathlib import Path
import re

T = D('1e-12')


def parse(text):
    blocks = re.findall(r'(?m)(?:^\|.*\|\n)+',text)
    return [[[part.strip().replace(',','') for part in r[1:-1].split('|')]
             for r in b.splitlines()[2:]] for b in blocks]


def span_limits(rms,width,factor):
    # Recover a conservative range from rounded inputs. For fixed e the
    # interval length rises until x = sqrt(e) then falls. For fixed x it
    # increases with e. Include the turning point for the upper bound.
    a,b = max(D(0),rms-T/2),rms+T/2
    e = width*factor
    lo,hi = e*D('0.999999'),e*D('1.000001')
    def length(x,error):
        return (x*x+error).sqrt()-max(D(0),x*x-error).sqrt()
    peak = min(max(hi.sqrt(),a),b)
    # Widen for binary64 arithmetic. Near x*x == e the lower root
    # can change by order sqrt(machine epsilon) times the local scale.
    scale = b+hi.sqrt()
    slack = D('1e-14')*scale
    if a*a<=2*hi:
        slack += D('1e-7')*scale
    return max(D(0),min(length(a,lo),length(b,lo))-slack),length(peak,hi)+slack


def check(text):
    assert re.findall(r'^## (.+)$',text,re.M)==['Normal chord','Roughness']
    assert text.count('721 observations and 16 sites.')==1
    assert text.count('Each cell still stores two bytes.')==1
    limits = []
    costs,rows1,decision1,rows2,decision2 = parse(text)
    n = int(re.search(r'display has ([\d,]+) changed coordinates',text)[1].replace(',',''))
    assert n>0 and len(costs)==5
    assert costs[0]==['Midpoint','0','8868','yes']
    assert costs[-1]==['One heat','—','245780','yes']
    fits = {}
    for b,(name,raw,total,ok) in zip((1,4,8),costs[1:-1],strict=True):
        assert name==f'Bit {b}' and int(raw)==(n*b+7)//8
        assert int(total)==8868+int(raw)
        assert ok==('yes' if int(total)<=245780 else 'no')
        fits[name] = ok=='yes'
    width = D(re.search(r'Total cut enclosure width is ([0-9.e+-]+)\. The',text)[1])
    assert 0<=width<=D('1e-15')
    span = D(re.search(r'uncertainty spans ([0-9.e+-]+)\. These',text)[1])
    assert span.is_finite() and span>=0
    # The printed values include rounding and a single conservative width
    # across all RMS rows. Only reject decisions contradicted by those bounds.
    slack = 2*span*D('1.000001')+T
    best = re.findall(r'Smallest qualifying width against Midpoint is \*\*([^*]+)\*\*. With the additional One heat comparison it is \*\*([^*]+)\*\*',text)
    assert len(best)==2
    for idx,(rows,decisions) in enumerate(((rows1,decision1),(rows2,decision2))):
        assert len(rows)==28 and len(decisions)==3
        series = {}
        names = ['Midpoint','Bit 1','Bit 4','Bit 8','Oracle','Free','One heat']
        for temp in ('-2','-3','-4','All'):
            series[temp] = values = {}
            for name in names:
                label,mode,peak,rms = rows.pop(0)
                assert (label,mode)==(temp,name)
                assert all(re.fullmatch(r'[0-2]\.\d{12}',v) for v in (peak,rms))
                x,y = D(peak),D(rms)
                limits.append(span_limits(y,width,4 if idx==0 else 1))
                assert 0<=y<=x<=2-idx
                values[mode] = x,y
            assert values['Free'][1]<=values['Oracle'][1]+T
            for name in names[:4]:
                assert values['Oracle'][1]<=values[name][1]+T
        for name in names:
            branch = [series[t][name] for t in ('-2','-3','-4')]
            x,y = series['All'][name]
            assert x==max(a for a,b in branch)
            assert abs(y-(sum(b*b for a,b in branch)/3).sqrt())<=T
        for b,(tag,main,also) in zip((1,4,8),decisions,strict=True):
            key = 'Bit '+tag
            assert tag==str(b) and {main,also}<=set(('yes','no','unresolved'))
            assert abs(values[key][0]-values['Midpoint'][0])<=2*T
            if not fits[key]:
                assert main==also=='no'
                continue
            if main=='no':
                assert also=='no'
            if also=='yes':
                assert main=='yes'
            for ref,decision in [('Midpoint',main),('One heat',also)]:
                if ref=='One heat' and main!='yes':
                    continue
                gain = values[ref][1]-values[key][1]
                if gain>T+slack:
                    assert decision=='yes'
                if gain<T-slack:
                    assert decision=='no'
        for j in (1,2):
            answer = next((b if row[j]=='yes' else 'unresolved' for row in decisions
                           for b in [row[0]] if row[j]!='no'),'none')
            assert answer==best[idx][j-1]
    assert max(l for l,h in limits)<=span*D('1.000001')
    assert span*D('0.999999')<=max(h for l,h in limits)


if __name__=='__main__':
    check(Path(__file__).with_name('Results.md').read_text())
    print('PASS risk payloads, RMS pooling, feasible widths and printed decisions')
