"""Measure early and late predictions inside an initial-state interval."""


def lengths(left,right,lower,upper):
    if not (left<right and lower<=upper):
        raise ValueError('Invalid interval')
    late = max(0,min(right,lower)-left)
    early = max(0,right-max(left,upper))
    return early,late,right-left-early-late
