"""Invented coordinate, packing, invalid input and archive controls."""
import numpy as np
import decoder_audit as audit
import decoder_cross as cross
import normal_pair as normals
from test_normal_pair import reject, same


def tests():
    # Agreement along one meridian also covers an offset crossing the pole.
    for u,v in (([.3,.4],[-.6,-.8]),([0,0],[.2,-.4]),([.14,0],[0,0])):
        fields = np.tile(np.array([u,v])[:,None,:],(1,221,1))
        same(normals.restore(fields,'Linear'), normals.restore(fields,'Arc'))
        assert cross.gap(*fields)[0] == 0
    fields = np.tile(np.array([[.3,0],[0,.2]])[:,None,:],(1,221,1))
    linear, arc = [normals.restore(fields, mode) for mode in cross.MODES]
    assert cross.maximum(linear,arc) > .001
    v = fields[1,0]
    for i,branch in enumerate((linear,arc)):
        same(branch[:,0], audit.angular(fields[0,0],v)[i])
    reject(cross.gap, fields[0]*20, fields[1])
    reject(cross.split, bytes(475), 'Direct')
    reject(cross.kind, bytes(476), bytes(476), 'bogus')
    reject(list, cross.parse_cross(['wrong']))
    reject(list, cross.parse_cross([cross.COLUMNS,'0 1 2']))
    reject(list, cross.parse_cross([cross.COLUMNS,' '.join(['nan']*20)]))
    assert cross.tag({'AA_E':None,'LL_E':0.},'AA','LL') == 'XX'
    for code in normals.CODECS:
        empty = bytes(476)
        h,c = cross.split(empty, code)
        assert len(h) == 32 and len(c) == 444
        assert cross.kind(empty, empty, code) == 'same'
        for i in range(476):
            edited = bytearray(empty)
            edited[i] = 1
            expected = 'scales' if any(any(x) for x in audit.representation(bytes(edited),code)[0]) else 'codes'
            assert cross.kind(empty, bytes(edited), code) == expected
        assert cross.kind(empty, bytes([1])*476,code) == 'both'
        for incoming in (False,True):
            f = np.zeros((2,221,2))
            f[0,0,0],f[1,0,1] = .125,-.25
            f[0,-1,1],f[1,-1,0] = .375,.5
            raw = b''.join(normals.write_field(x,code,incoming) for x in f)
            alt = audit.crossing(raw,code,incoming)[-1]
            for mode, test in zip(cross.MODES,alt,strict=True):
                same(normals.decode(raw,mode,code,incoming),test)
            # Changing the direction of an action exchanges the two branches.
            pair = normals.restore(f,'Arc')
            forward, backward = [cross.score(x,code,incoming) for x in (pair,pair[::-1])]
            assert forward[1] == backward[1]
            same(forward[:1]+forward[2:],backward[:1]+backward[2:])
    archive = (cross.HERE/'decoder.txt').read_text().splitlines()
    from trace import inputs
    first = next(inputs())
    group = archive[:7]
    assert audit.audit(group,[first]) == 6
    for column, value in ((5,'scales'),(6,'0.01'),(12,'0.1'),(18,'0.1')):
        altered = group[1].split()
        altered[column] = value
        try:
            audit.audit([group[0], ' '.join(altered), *group[2:]],[first])
        except AssertionError:
            continue
        raise AssertionError('accepted a changed archive')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    tests()
    print('PASS meridians, 1428 byte classifications, borders, exchange and four edits')
