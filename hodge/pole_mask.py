"""A branch-local display correction. Never update the decoded predictor."""
import numpy as np

POLE = np.array([0.,0.,1.])
SITES = 221
SIZE = 28


def image(a):
    x = np.asarray(a,dtype=float)
    if (x.shape!=(SITES,3) or not np.isfinite(x).all()
            or np.max(abs(np.linalg.norm(x,axis=1)-1))>1e-12):
        raise ValueError('expected a registered unit field')
    return x


def flags(source):
    bit = (image(source)==POLE).all(axis=1)
    return np.packbits(bit,bitorder='little').tobytes()


def read(payload):
    if not isinstance(payload,bytes) or len(payload)!=SIZE or payload[-1]&224:
        raise ValueError('invalid pole flags')
    return np.unpackbits(np.frombuffer(payload,dtype=np.uint8),
                         bitorder='little',count=SITES).astype(bool)


def display(decoded,payload,apply=True):
    values = image(decoded).copy()
    mask = read(payload)
    if apply:
        values[mask] = POLE
    return values


def write(branch,mode):
    from visit_stream import encode
    source = tuple(branch)
    raw,_ = encode(source,mode)
    return raw+b''.join(flags(x) for x in source)


def decode(stream,apply=True):
    from visit_stream import decode as original
    if not isinstance(stream,bytes) or len(stream)<4*SIZE+4:
        raise ValueError('invalid recording')
    raw,tail = stream[:-4*SIZE],stream[-4*SIZE:]
    # Finish every feedback update before making a display correction.
    values = original(raw)
    return np.stack([display(v,tail[j*SIZE:(j+1)*SIZE],apply)
                     for j,v in enumerate(values)])
