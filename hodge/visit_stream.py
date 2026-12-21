"""A causal chart predictor with an explicit preview or reset tag."""
import numpy as np
from normal_pair import K, chart, exp, lift, read_field, write_field

MODES = ('Independent', 'Commit', 'Preview', 'Clear')
COUNT = 4
FIELD = 238


def update(state, tag, payload):
    if tag==3:
        if payload:
            raise ValueError('payload on reset')
        value = np.zeros_like(state)
    elif tag in (0,1,2):
        block = read_field(payload,'Split',False)
        value = block if tag==0 else state+block
    else:
        raise ValueError('invalid record')
    return value, state if tag==2 else value


def render(coords):
    result = exp(K,lift(coords))
    if not np.isfinite(result).all():
        raise ValueError('invalid normals')
    return result


def encode(branch, mode):
    if mode not in MODES:
        raise ValueError('unrecognized mode')
    state = np.zeros((221,2))
    stream = bytearray()
    displayed = []
    for i, normal in enumerate(branch):
        image = np.asarray(normal, dtype=float)
        if (i>=COUNT or image.shape!=(221,3) or not np.isfinite(image).all()
                or np.any(image[:,2]<=0) or np.max(abs(np.linalg.norm(image,axis=1)-1))>1e-12):
            raise ValueError('expected four upward normal maps')
        if mode=='Clear' and np.all(image==K):
            tag, payload = 3, b''
        else:
            tag = 0 if mode=='Independent' else 2 if mode=='Preview' and i==1 else 1
            coords = chart(image)
            payload = write_field(coords if tag==0 else coords-state, 'Split', False)
            if len(payload)!=FIELD:
                raise AssertionError('field size')
        value,state = update(state, tag, payload)
        displayed.append(render(value))
        stream.append(tag)
        stream.extend(payload)
    if len(displayed)!=COUNT:
        raise ValueError('missing visit')
    return bytes(stream),np.stack(displayed)


def decode(stream):
    state = np.zeros((221,2))
    images,offset = [],0
    for _ in range(COUNT):
        if offset >= len(stream):
            raise ValueError('missing tag')
        tag = stream[offset]
        offset += 1
        size = 0 if tag==3 else FIELD
        displayed,state = update(state,tag,stream[offset:offset+size])
        offset += size
        images.append(render(displayed))
    if offset != len(stream):
        raise ValueError('extra bytes')
    return np.stack(images)
