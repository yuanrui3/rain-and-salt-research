"""Generate the training fixture and load only the completed development storms."""
from pathlib import Path
import json
import numpy as np

N = 96


def check_design():
    # All sites have odd numerators over powers of two after reduction.
    # j/16 reduces to a denominator <= 16. The other families start odd.
    # Distinct reduced denominators prove nonintersection without sampling.
    families = ((8,5,128),(2,1,32),(2,1,256),(2,1,8192))
    denominators = set()
    for stride,offset,den in families:
        assert stride%2==0 and offset%2==1
        assert den>16 and den & (den-1)==0 and den not in denominators
        denominators.add(den)


def sites(*, development=False):
    if type(development) is not bool:
        raise TypeError("Use the declared training or development mode")
    check_design()
    j=np.arange(16)
    return (2*j+1)/32 if development else (8*j+5)/128


def weather(*, development=False):
    if type(development) is not bool:
        raise TypeError("Use the declared training or development mode")
    if development:
        return load_storms()
    rng = np.random.default_rng(41901)
    def u(lo, hi):
        return rng.uniform(lo, hi, N)
    h = u(-.5, 1.5)
    start = np.stack([h, np.where(h < 0, u(0., .5), 0.)], 1)
    offshore = u(.03, .42)
    def segment(t, rain, seconds):
        return np.column_stack((offshore, np.broadcast_to(seconds, (N,)), t, u(1, 8),
                                u(-.4, .09), u(.1, .95), u(3, 17), rain,
                                u(55, 98), u(0, .08)))
    dry = np.zeros(N)
    prefix = np.stack([segment(u(-7, .5), dry, 3600) for _ in range(3)])
    wetcold = np.arange(N) % 2 == 0
    first = segment(np.where(wetcold, u(-8, -2), u(1, 5)), u(.4, 4), rng.integers(2, 10, N)*900)
    second = segment(np.where(wetcold, u(1, 5), u(-8, -2)), dry, rng.integers(2, 10, N)*900)
    tail = segment(u(-4, 2), dry, rng.integers(1, 5, N)*900)
    assert np.all(first[:,7] > 0) and np.all(second[:,7] == 0)
    return start[:,None,:], prefix, (first, second, tail)

def load_storms():
    lines = Path(__file__).with_name('storms.jsonl').read_text().splitlines()
    data = np.array([json.loads(row) for row in lines], dtype=np.float64)
    assert data.shape == (96, 62) and np.isfinite(data).all()
    assert np.unique(data, axis=0).shape == data.shape
    start = data[:, None, :2].copy()
    blocks = data[:, 2:].reshape(96, 6, 10).transpose(1, 0, 2).copy()
    assert (blocks[:3, :, 1] == 3600).all()
    assert (blocks[3, :, 7] > 0).all() and (blocks[4:, :, 7] == 0).all()
    return start, blocks[:3], tuple(blocks[3:])
