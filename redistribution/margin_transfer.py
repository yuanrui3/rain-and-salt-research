"""Weight validation for the single-interval comparator."""


def check(weights,eta):
    if not weights or sum(weights)!=1 or min(weights)<=0 or not 0<=eta<=1:
        raise ValueError('require positive nominal weights and a variation radius in [0,1]')
