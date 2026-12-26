"""Exact hinge sum bounds for positive integer pressures with a known peak."""


def bounds(count,total,peak,threshold):
    values = (count,total,peak,threshold)
    if any(type(x) is not int for x in values) or min(values)<0:
        raise ValueError('Expected nonnegative integer summaries')
    if count == 0:
        if peak or total:
            raise ValueError('Nonzero pressure without loaded ticks')
        return 0,0
    if peak < 1 or not peak+count-1 <= total <= peak*count:
        raise ValueError('Impossible pressure summaries')
    def h(q):
        return max(q-threshold,0)
    if count==1 or peak==1:
        return count*h(peak),count*h(peak)
    remaining = count-1
    mean0,up = divmod(total-peak,remaining)
    low = h(peak)+(remaining-up)*h(mean0)+up*h(mean0+1)
    full,extra = divmod(total-peak-remaining,peak-1)
    high = (1+full)*h(peak)+(remaining-full)*h(1)
    if extra:
        high += h(1+extra)-h(1)
    return low,high
