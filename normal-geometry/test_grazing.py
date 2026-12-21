"""Check a cubic directional mean square where the vector sum vanishes."""
from decimal import Decimal as D, localcontext
from decimal_angles import circle
from lamp_decimal import bisectors, interaction, projection


def check():
    with localcontext() as ctx:
        ctx.prec = 72
        coefficient = 32*(D(2).sqrt()-1)/(9*circle(72))
        for k in (0, 2, 4, 8, 12, 16, 20, 24, 28):
            slope = 2.**(-k)
            # Binary-exact inputs. Both methods normalize internally.
            p = [(sx*slope, sy*slope, 1.)
                 for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1))]
            c = 1/(1+2*D(slope)**2).sqrt()
            a = c*D(slope)
            for method in (projection, bisectors):
                q, chord = interaction(p, method, 72)
                assert chord < D('1e-130')
                ratio = q/a**3
                assert coefficient*c**4 <= ratio <= coefficient/c
                if k == 28:
                    assert abs(ratio-coefficient) < D('1e-16')
                lower, _ = interaction(p, method, 52)
                assert abs(lower-q) < D('1e-45')


if __name__ == '__main__':
    check()
    print('PASS cubic bounds for nine tilts with two kernels and two precisions')
