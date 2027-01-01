"""Integer endpoints only. A time support is closed. Recovery is half open."""


def membership(a, b, left, right, horizon):
    if (any(type(t) is not int for t in (a,b,left,right,horizon))
            or a > b or left >= right or horizon <= 0):
        raise ValueError('invalid clock')
    possible = b > left and a < right+horizon
    certain = a >= right and b <= left+horizon
    state = 1 if b <= left else 0 if a >= right else None
    return possible, certain, state


def relevant(first, step, width, lead, tail, left, right, horizon):
    """Inclusive index range for all potentially relevant ticks, even off the roster."""
    if (any(type(t) is not int for t in (first,step,width,lead,tail,left,right,horizon))
            or not 0 < width <= step or min(lead,tail)<0 or left>=right or horizon<=0):
        raise ValueError('invalid grid')
    # Prior tick must have tick + width - 1 + tail > left.
    low = (left-first-width+1-tail)//step + 1
    high = (right+horizon-1+lead-first)//step
    return low, high
