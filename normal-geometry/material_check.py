"""Two numerical paths, length and registration faults."""
import numpy as np
from material_record import write,read,SIZE,TILE
from slope_guard import encode
from rough_pair import fields,decode,measure
from score import observations
from pair_storage import metrics


def main():
    print('arm frost bytes peak_angle relative_normal peak_rough relative_rough swapped_tiles changed_cells')
    for (arm,frost,a,b),(name,kind,u,v) in zip(observations(),fields(),strict=True):
        assert (arm,frost)==(name,kind)
        data = write(a,u)
        got = read(data)
        normal,rough = got[...,:3],got[...,3]
        for x,y in [(a,u),(b,v)]:
            _,ref = encode(x,None,False)
            np.testing.assert_allclose(normal,ref,atol=1e-12,rtol=0)
            np.testing.assert_allclose(rough,decode(y,10,12,.125),atol=1e-12,rtol=0)
        angle,_,error = metrics(a,normal)
        peak,relative = measure(u,rough)
        assert angle<=.01 and error<=.1 and peak<=1/1024 and relative<=.1
        for bad,reason in [(data[:-1],'length'),(data+b'x','length'),(bytes([data[0]|252])+data[1:],'reserved')]:
            try:
                read(bad)
            except ValueError as exc:
                assert str(exc)==reason
            else:
                raise AssertionError('accepted corruption')
        rows = got.reshape(328,2,16,4)
        j = next(i for i in range(1,328) if not np.array_equal(rows[0],rows[i]))
        raw = format(int.from_bytes(data,'big'),f'0{SIZE*8}b')
        blocks = [raw[i:i+TILE] for i in range(0,len(raw),TILE)]
        blocks[0],blocks[j] = blocks[j],blocks[0]
        moved = read(int(''.join(blocks),2).to_bytes(SIZE,'big'))
        changes = (moved!=got).any(axis=-1).sum()
        expected = rows.copy()
        expected[[0,j]] = rows[[j,0]]
        assert changes>0 and np.array_equal(moved,expected.reshape(got.shape))
        print(arm,frost,len(data),*(f'{t:.10f}' for t in [angle,error,peak,relative]),f'0/{j}',changes)


if __name__=='__main__':
    main()
