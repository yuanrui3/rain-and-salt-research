"""Reconstruct all four response vectors directly from the plotted coordinates."""
from math import cos,sin,radians,dist
from pathlib import Path
from xml.etree import ElementTree as ET
from normal_actions import draw

base = Path(__file__).resolve().parent
doc = (base/'Action.md').read_text()
text = (base/'normal_actions.svg').read_text()
assert draw()==text and '(normal_actions.svg)' in doc


def normal(t):
    return sin(radians(t)),0,cos(radians(t))


def subtract(a,b):
    return tuple(x-y for x,y in zip(a,b))


def check(svg):
    root = ET.fromstring(svg)
    losses = []
    for i in range(2):
        errors = []
        for j in range(2):
            def angle(name):
                node, = root.findall(f".//*[@id='{name}{i}{j}']")
                assert int(node.attrib['cy'])==160+103*i+40*j
                return (int(node.attrib['cx'])-516)/17
            a,b = angle('park'),angle('idle')
            assert a==(-12,-8)[j] and b==((6,6),(2,-2))[i][j]
            predicted = subtract(normal(b),normal(a))
            actual = subtract(normal(0),normal(a))
            errors.append(subtract(predicted,actual))
        A = sum(dist(e,(0,0,0))**2 for e in errors)/2
        I = dist(*errors)**2
        for x,v in zip((747,876),(A,I)):
            node, = root.findall(f".//*[@x='{x}'][@y='{186+103*i}']")
            assert node.text==f'{v:.6f}'
        losses.append((A,I))
    assert losses[0][0]>losses[1][0]>0 and losses[0][1]<1e-30<losses[1][1]


check(text)
for wrong in (text.replace('cx="618"','cx="619"'),text.replace('0.004872','0.000000')):
    try:
        check(wrong)
    except AssertionError:
        continue
    raise AssertionError('Altered plot accepted')
print('PASS four plotted normal responses, both loss rankings and two damaged plots')
