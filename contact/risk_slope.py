"""Additional sufficient condition for signed roughness on the two-zone path."""


def compare(first, second):
    if not (0 <= first <= 1 and 0 <= second <= 1):
        raise ValueError('diameters must belong to [0,1]')
    if first > 0 and 2*first >= 3*second:
        return 'larger'
    if second > 0 and 2*second >= 3*first:
        return 'smaller'
    return 'unresolved'
