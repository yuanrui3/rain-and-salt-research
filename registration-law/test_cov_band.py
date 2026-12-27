"""Check the density-band figure against certified bounds and chart coordinates."""
from fractions import Fraction as F
from pathlib import Path
from xml.etree import ElementTree as ET
from cov_band import LOW,HIGH,figure

base = Path(__file__).parent
svg = (base/'cov_band.svg').read_text()
assert svg==figure()
doc = ET.fromstring(svg)
assert '1 2393/16384 10025/65536' in (base/'BoundedCov.md').read_text()
assert 'best 11195/131072' in (base/'CovLimit.md').read_text()
assert LOW==F(2393,16384) and HIGH==2*F(11195,131072)
ns = '{http://www.w3.org/2000/svg}'
for line,c in zip(doc.iter(ns+'polyline'),[LOW,HIGH],strict=True):
    origin,end = line.attrib['points'].split()
    assert origin=='100.000,480.000'
    x,y = map(F,end.split(','))
    assert x==900 and abs((480-y)/2000-c)<F(1,2000000)
for point,c in zip(doc.iter(ns+'circle'),[LOW,HIGH],strict=True):
    assert point.attrib['cy']=='280'
    assert abs((F(point.attrib['cx'])-100)*c/800-F(1,10))<F(1,1000000)
assert HIGH/2<F(1,10)<LOW
print('PASS two exact envelope slopes and both threshold crossings')
