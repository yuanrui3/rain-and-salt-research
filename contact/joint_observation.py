"""Preserve equality of vector increments using a balanced radix."""
from shaded_window import word_count, prefix_count


def project(rows,maximum):
    if type(maximum) is not int or maximum<=0 or not rows or not rows[0]:
        raise ValueError('Expected positive maximum and nonempty vector table')
    levels = []
    for row in rows:
        if len(row)!=len(rows[0]):
            raise ValueError('Mixed widths')
        value = 0
        for component in row:
            if type(component) is not int or not 0<=component<=maximum:
                raise ValueError('Invalid channel value')
            value = value*(2*maximum+1)+component
        levels.append(value)
    return tuple(levels)


def vector_count(rows,maximum):
    levels = project(rows,maximum)
    total = word_count(levels)
    assert total == prefix_count(levels)
    return total
