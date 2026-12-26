"""Edge responses under at most h further unit changes."""
from shaded_window import differences, word_count, prefix_count


def refine(colors):
    # Zero is the class of a collapsed edge, which cannot separate again.
    ids = {(0,0,0):0}
    padded = (0,*colors,0)
    return tuple(ids.setdefault(key,len(ids))
                 for key in zip(padded,padded[1:],padded[2:]))


def counts(values,horizons):
    horizons = tuple(horizons)
    if not horizons or any(type(h) is not int or h<0 for h in horizons):
        raise ValueError('Need nonnegative integer horizons')
    colors = differences(values)
    result = {}
    for h in range(max(horizons)+1):
        if h in horizons:
            # Use class identifiers as a difference word, never as output levels.
            levels = [0]
            for c in colors:
                levels.append(levels[-1]+c)
            a = word_count(levels)
            b = prefix_count(levels)
            assert a == b and a >= result.get(max(result,default=-1),1)
            result[h] = a
        colors = refine(colors)
    return result
