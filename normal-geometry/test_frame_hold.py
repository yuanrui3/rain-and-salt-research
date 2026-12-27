"""Scalar decision replay at both tile extremes and independent angle audit."""
from math import fsum,cos,sin,radians
from pathlib import Path
import numpy as np
from frame_hold import PATH
from hold_policy import step
from pair_storage import PAIRED
from score import observations
from tile_pack import frame


def select(data,index,angle,name,old):
    row,schedule = divmod(index,2)
    c,s = cos(radians(angle)),sin(radians(angle))
    pairs = [[(c*x+s*z,y,c*z-s*x) for x,y,z in endpoint]
             for endpoint in data[row,2*schedule:2*schedule+2].tolist()]
    if old is not None:
        matrix = frame(old[0]/31,old[1]/31)
        def local(p):
            return [fsum(a*b for a,b in zip(axis,p)) for axis in matrix.T]
        def fits(u,v):
            x,y,z = local(u)
            X,Y,Z = local(v)
            scale = z+Z if name=='slope_delta' else 2
            return (min(z,Z)>0 and max(abs(x+X),abs(y+Y))<=scale/8
                    and max(abs(x-X),abs(y-Y))<=1/32)
        if all(fits(u,v) for u,v in zip(*pairs)):
            return old
    x,y,z = map(fsum,zip(*(pairs[0]+pairs[1])))
    return round(31*x/z),round(31*y/z)


def main():
    lines = Path(__file__).with_name('frame-hold.txt').read_text().splitlines()
    for arm,kind,_,field in observations():
        for name in PAIRED:
            old = {0:None,327:None}
            previous = None
            peaks = []
            for angle in PATH:
                c,s = cos(radians(angle)),sin(radians(angle))
                x = field @ np.array([[c,0,-s],[0,1,0],[s,0,c]])
                previous,y = step(x,name,previous,True)
                for k in old:
                    old[k] = select(field,k,angle,name,old[k])
                    assert tuple(previous[k])==old[k]
                angle_map = np.arctan2(np.linalg.norm(np.cross(x,y),axis=-1),(x*y).sum(axis=-1))
                peaks.append(np.degrees(angle_map.max()))
            row, = [r.split() for r in lines if r.startswith(f'{arm} {kind} {name} retain ')]
            assert abs(max(peaks)-float(row[9]))<=1e-10
            assert sum(v>.01 for v in peaks)==int(row[-1])
    print('PASS scalar header selections on first and last tiles and retained peak angles')


if __name__=='__main__':
    main()
