"""Header selection uses only current tile data and previous integer headers."""
import numpy as np
from tile_frame import basis, tiles
from pair_storage import slope, restore


def rotated(tile,headers):
    matrix = basis(headers/31)
    return tile @ matrix[:,None],matrix


def valid(x,name):
    p = x.mean(axis=1)
    center = slope(p) if name=='slope_delta' else p[...,:2]
    return ((x[...,2]>0).all(axis=(1,2)) &
            (abs(center)<=.125).all(axis=(1,2)) &
            (abs(x[:,0,:,:2]-x[:,1,:,:2])<=1/32).all(axis=(1,2)))


def step(field,name,previous,hold):
    assert name in ('slope_delta','xy_delta')
    tile = tiles(field)
    coordinates = slope(tile.sum(axis=(1,2)))
    assert abs(coordinates).max()<=1
    selected = np.rint(coordinates*31).astype(np.int16)
    if hold and previous is not None:
        prior,_ = rotated(tile,previous)
        keep = valid(prior,name)
        selected[keep] = previous[keep]
    x,matrix = rotated(tile,selected)
    if not valid(x,name).all():
        raise ValueError('tile overflow after selection')
    y = restore(x,name,10,13,.125) @ matrix.transpose(0,2,1)[:,None]
    return selected,y.reshape(field.shape)
