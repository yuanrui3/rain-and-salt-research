"""Read a tagged sequence without calling the visit codec.

Check writing against the independent spatial writer at the predictor actually
used by the encoder. Check reading along a second, independent feedback path.
"""
from io import BytesIO
import numpy as np
from normal_pair import read_field
from pair_reader import field, meridian
from pair_audit import layouts, polar
from visit_boundary import boundaries


def replay(data, source, mode, *, terminal_report=None):
    stream = BytesIO(data)
    if len(source)!=4 or mode not in ('Independent','Commit','Preview','Clear'):
        raise ValueError('unknown stream')
    writer_state = np.zeros((221,2))
    reader_state = np.zeros((221,2))
    images = []
    committed = []
    for j, normals in enumerate(source):
        tag = stream.read(1)
        vertical = np.array_equal(normals,np.tile([0.,0.,1.],(221,1)))
        if mode=='Clear' and vertical:
            expected = 3
        else:
            expected = {'Commit':1,'Clear':1,'Independent':0,'Preview':[1,2,1,1][j]}[mode]
        if tag != bytes([expected]):
            raise ValueError('unexpected tag')
        if expected==3:
            read = np.zeros_like(reader_state)
            written = np.zeros_like(writer_state)
            committed.clear()
        else:
            raw = stream.read(238)
            xy = np.array([polar(n) for n in normals])
            residual = xy if expected==0 else xy-writer_state
            # One field only. The reference writer groups the original grid
            # by outgoing edge, then applies the divergence and curl formulas.
            check = layouts([residual],False)['Split']
            if j==3 and vertical and terminal_report is not None:
                # A diagnostic is allowed only on the original writer's
                # own bytes. Never accept a flipped nibble as a test result.
                from normal_pair import write_field
                if write_field(residual,'Split',False)!=raw:
                    raise ValueError('wrong terminal payload')
                terminal_report.extend(boundaries(
                    committed if expected else [],raw,check))
            elif check!=raw:
                raise ValueError('spatial encoding disagreement')
            if expected==0:
                committed = [raw]
            elif expected==1:
                committed.append(raw)
            read = field(BytesIO(raw))
            written = read_field(raw,'Split',False)
            if expected!=0:
                read += reader_state
                written += writer_state
        np.testing.assert_allclose(read,written,atol=2e-14,rtol=0)
        images.append([meridian(x)[:,2] for x in read])
        if expected!=2:
            reader_state,writer_state = read,written
    if stream.read(1):
        raise ValueError('extra record')
    return np.array(images)
