"""Independent local collisions and exact four-light example."""
from itertools import combinations
import numpy as np


def unit(v):
    return v/np.linalg.norm(v)


def realize(center, chord):
    h = chord/np.linalg.norm(chord)
    mid = unit(center-h*(center @ h))*np.sqrt(1-chord @ chord/4)
    return np.stack((mid+chord/2,mid-chord/2))


def check(lamps):
    m = min((unit(np.array([s*3, s*4, .01])) for s in (-1,1)),
            key=lambda n: (lamps @ n > 0).sum())
    mask = lamps @ m > 0
    assert (lamps @ m != 0).all() and mask.sum() <= 2
    null = np.linalg.svd(lamps[mask], full_matrices=True)[2][-1]
    d = .0005*unit(np.cross(m, [0,0,1]))
    pairs = np.stack([realize(m,d),realize(m,d+2e-7*null)])
    assert (pairs[..., 2] > 0).all()
    assert np.max(abs(np.linalg.norm(pairs,axis=-1)-1)) < 1e-12
    dots = pairs @ lamps.T
    assert np.all(dots*np.where(mask,1,-1) > 0)
    y = np.maximum(0,dots)
    gap = (y[0,0]-y[0,1])-(y[1,0]-y[1,1])
    assert np.max(abs(gap)) < 1e-12
    chords = pairs[:,0]-pairs[:,1]
    assert np.linalg.norm(chords[0]-chords[1]) > 1e-7


def test():
    axes = np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1]])
    # Normals multiplied by five.
    n = np.array([[-3,0,4],[-4,0,3],[0,0,5],[-3,0,4]])
    assert np.all((n*n).sum(axis=1) == 25)
    light = np.maximum(0,n @ axes.T)
    assert np.array_equal(light[0]-light[1]-light[2]+light[3],[0,2,0,0,0])
    extra = np.array([[3,0,4],[-3,0,4],[0,3,4],[0,-3,4]])/5
    count = 0
    for group in combinations(np.vstack((axes,extra)),4):
        check(np.stack(group))
        count += 1
    assert count == 126
    print('PASS four-light collision and 126 local four-light constructions')


if __name__ == '__main__':
    test()
