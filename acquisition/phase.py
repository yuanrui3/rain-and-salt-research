"""Alignment of two angular quotients. Angles throughout the code are radians."""
from math import acos, atan2, cos, hypot, sin

U,V = (40.,0.),(41.,1.8)


def quotient(target,reference):
    if reference==0:
        raise ValueError('no fourth-harmonic signal on reference')
    return 64*target/reference


def critical():
    alpha = atan2(V[1],V[0])
    a,b = hypot(*U),hypot(*V)
    return (alpha-acos((a*a+b*b-4)/(2*a*b)))/4


def center(delta):
    """Later reading expressed in the earlier frame."""
    c,s = cos(4*delta),sin(4*delta)
    x,y = V
    return c*x+s*y,c*y-s*x


def midpoint(delta):
    x,y = center(delta)
    return (x+U[0])/2,y/2


def chord(origin,phi):
    """Radial interval cut by a ray through a unit disk away from the origin."""
    x,y = origin
    a,b = cos(phi),sin(phi)
    cross,along = a*y-b*x,a*x+b*y
    if abs(cross)>1 or along<=0:
        return None
    width = ((1-cross)*(1+cross))**.5
    return along-width,along+width
