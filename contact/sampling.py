"""Sampled release rules. No knowledge of command timing."""
def estimates(samples):
    # Each observation is (tick, loaded, clear).
    seen = False
    first = clean = start = None
    count = 0
    gap = interrupted = False
    for tick,loaded,clear in samples:
        if loaded and clear:
            raise ValueError('inconsistent observation')
        if loaded:
            seen = True
            interrupted |= gap
        if not seen:
            continue
        if not loaded:
            gap = True
            if first is None:
                first = tick
        if clear:
            if clean is None:
                clean = tick
            if not count:
                start = tick
            count += 1
        else:
            count = 0
    return first,clean,start if count>=3 else None,interrupted
