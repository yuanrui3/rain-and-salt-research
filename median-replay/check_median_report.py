"""Verify rounded scores against the previous controls and scalar inequalities."""
from decimal import Decimal as D
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
T = D('1e-12')


def tables(text):
    return [[[c.strip() for c in line[1:-1].split('|')] for line in block.splitlines()[2:]]
            for block in re.findall(r'(?m)(?:^\|.*\|\n)+',text)]


def check(text,prior):
    if 'No decisions.' in text:
        from fractions import Fraction
        assert not tables(text)
        m,i,t = map(int,re.search(r'First unresolved midpoint at (-[234]) °C, record (\d+), time (\d+) s',text).groups())
        assert 0<=i<2218 and 0<=t<=7200 and t%10==0
        l,h = map(Fraction,re.search(r'Enclosure \[([0-9/]+), ([0-9/]+)\]',text).groups())
        left,right,mid = map(Fraction,re.search(r'Record endpoints ([0-9/]+) and ([0-9/]+), midpoint ([0-9/]+)\.',text).groups())
        assert 0<=left<l<=mid<=h<right<=1
        assert mid==(left+right)/2
        assert (left==0)==(i==0) and (right==1)==(i==2217)
        assert all((v*(2**32-1)).denominator==1 for v in (left,right))
        return
    assert '2,218 records, 8,868 shared bytes and two bytes per saved cell' in text
    assert re.findall(r'^## (.*)$',text,re.M)==['Normal chord','Roughness']
    _,normal,_,rough,_ = tables(prior)
    width = D(re.search(r'Total cut enclosure width is ([0-9.e+-]+)\. The',prior)[1])
    assert 0<=width<=D('1e-15')
    # Prior reports seven significant digits. Use its upper edge.
    upper = width*D('1.000001')
    rows1,dec1,rows2,dec2 = tables(text)
    labels = {'Equal blend':'Midpoint','Four bits':'Bit 4','Fine heat':'One heat','Free':'Free'}
    for i,(rows,dec,control) in enumerate(((rows1,dec1,normal),(rows2,dec2,rough))):
        assert len(rows)==20
        known = {(tag,key):(D(x),D(y)) for tag,key,x,y in control}
        data = {}
        for tag in ('-2','-3','-4','All'):
            for label in ('Median heat',*labels):
                t,k,x,y = rows.pop(0)
                assert (t,k)==(tag,label)
                assert all(re.fullmatch(r'\d\.\d{12}',v) for v in (x,y))
                a,b = D(x),D(y)
                assert 0<=b<=a<=2-i
                if label in labels:
                    u,v = known[t,labels[k]]
                    assert abs(u-a)<=T and abs(v-b)<=T
                data[t,k] = a,b
            # The median chooses one endpoint. The other endpoint attains
            # the full chord. Invert the equal blend's half-angle formula.
            radius = data[tag,'Equal blend'][0]
            diameter = 2*radius*((1-radius*radius/4).sqrt() if i==0 else 1)
            assert abs(data[tag,'Median heat'][0]-diameter)<=3*T
            median = data[tag,'Median heat'][1]
            free = data[tag,'Free'][1]
            assert free<=median+T and median<=D(2).sqrt()*free+3*T
        peaks,errors = zip(*(data[t,'Median heat'] for t in ('-2','-3','-4')))
        peak,rms = data['All','Median heat']
        assert peak==max(peaks) and abs(rms-(sum(e*e for e in errors)/3).sqrt())<=T
        for k,(name,answer) in zip(('Equal blend','Four bits','Fine heat'),dec,strict=True):
            assert k==name and answer in ('yes','no','unresolved')
            # Enclose both RMS values from decimal rounding and the
            # independently published sum of enclosure widths.
            error = (4 if i==0 else 1)*upper
            def bounds(x):
                a = max(D(0),x-T/2)
                return max(D(0),a*a-error).sqrt(),((x+T/2)**2+error).sqrt()
            a,b = bounds(data['All',k][1])
            x,y = bounds(rms)
            if a-y>T+D('1e-15'):
                assert answer=='yes'
            if b-x<T-D('1e-15'):
                assert answer=='no'



if __name__=='__main__':
    check((ROOT/'median-replay/Results.md').read_text(),(ROOT/'return-risk/Results.md').read_text())
    print('PASS restored heat rows, controls, pooled decisions and channel bounds')
