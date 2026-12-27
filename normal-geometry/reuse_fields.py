"""Material stage reader for ReuseDriftPlan.md."""
import numpy as np
from active_reuse import gates
from material_record import write,read,TILE
from tile_reuse import take
from score import observations
from rough_pair import fields


def stages():
    active = gates()
    panels = {}
    for (arm,name,a,b),(key,label,u,v) in zip(observations(),fields(),strict=True):
        assert (arm,name)==(key,label)
        mask = np.array(active[arm],dtype=bool)
        assert mask.sum()==101
        records = []
        for normals,rough in ((a,u),(b,v)):
            raw = np.concatenate((normals,rough[...,None]),axis=-1)
            data = write(normals,rough)
            equal = np.array([take(data,i*2*TILE,TILE)==take(data,(2*i+1)*TILE,TILE) for i in range(164)])
            records.append((raw[mask],read(data)[mask],equal[mask]))
        assert np.array_equal(records[0][2],records[1][2])
        panels.setdefault(arm,{})[name] = records
    return panels
