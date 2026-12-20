"""Test the scalar checker with synthetic readouts and deliberate faults."""
from math import exp
from unittest.mock import patch
from xml.etree import ElementTree as ET
import numpy as np
import finite
import finite_check as audit
from shutter import Shutter
from shutter_figure import figure


def test():
    # The first branch falls from code 11 to 10 at +30 s. Its centre,
    # and the other three numerators below, stay away from half ties.
    def sample(i,t):
        return (10.5*exp((30-t)*.55/3600) if i==0 else (0.,8.,6.,4.)[i])/255
    def read(state,t):
        return np.array([sample(i,t) for i in range(4)])
    with patch.object(finite,'read',read),patch.object(audit,'physical',sample):
        events = finite.transitions(None)
        assert len(events)==1 and events[0][1:]==(0,10)
        assert abs(events[0][0]-30)<1e-8
        codes = np.array([[11,8,6,4],[10,8,6,4]])
        model = finite.study.load_model()
        outputs = {}
        for mode in ('reference','neural'):
            target = finite.drift(read(None,0),mode,model)
            rows = np.array([finite.drift(x/255.,mode,model) for x in codes])
            sensor = Shutter([-120,30,120],rows)
            np.testing.assert_allclose(sensor.average(60),.75*rows[0]+.25*rows[1],
                                       rtol=0,atol=1e-13)
            outputs[mode] = target,sensor,rows
        audit.check(events,codes,outputs)
        svg = ET.fromstring(figure(outputs))
        curves = svg.findall('{*}polyline')
        dots = svg.findall('{*}circle')
        assert len(curves)==4 and len(dots)==5
        for i,(curve,dot) in enumerate(zip(curves,dots[1:],strict=True)):
            xy = np.array([list(map(float,s.split(','))) for s in curve.get('points').split()])
            assert np.all(np.diff(xy[:,0])>=0) and np.all((xy[:,1]>=155)&(xy[:,1]<=358))
            left = 70+482*(i//2)
            assert xy[0,0]==left and xy[-1,0]==left+408
            assert float(dot.get('cx'))==left+204
            assert [float(dot.get('cx')),float(dot.get('cy'))] in xy.tolist()
            if i%2:
                assert xy[0,1]==358
        def reject(*args):
            try:
                audit.check(*args)
            except (AssertionError,ValueError):
                return
            raise AssertionError('checker accepted a changed record')
        reject([(29.,0,10)],codes,outputs)
        reject([],codes,outputs)
        reject(events,codes[::-1],outputs)
        reject(events,codes,{'reference':outputs['reference']})
        ref,sensor,rows = outputs['reference']
        for new in ((ref+.001,sensor,rows),(ref,sensor,rows[::-1]),
                    (ref,Shutter([-120,30,120],rows[::-1]),rows)):
            reject(events,codes,{**outputs,'reference':new})


if __name__=='__main__':
    test()
    print('PASS isolated transition, lamp reconstruction and seven corruptions')
