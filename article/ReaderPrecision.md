# How many digits does the percentage need?

[Initial plan](ReaderPrecisionPlan.md) · [Cell bounds](reader-precision.txt) · [Calculation](reader_precision.py) · [Last-digit check](ReaderDigitsPlan.md) · [Enumeration](reader_digits.py) · [Witnesses](reader-digits.txt) · [Integer verification](test_reader_precision.py)

The [paper’s table](ShortPaper.md) shows enough digits to establish all four directions. The roughness percentage is unusually close to a rounding boundary. The eight-place entries 0.00066049 and 0.00076980 imply a relative increase near 16.54983%. The unprinted digits could move that value across 16.55%.

| Quantity | First precision for direction | First precision for the abstract percentage |
| --- | ---: | ---: |
| Thickness drift | 5 | 7 |
| Thickness contrast error | 6 | Not reported |
| Roughness drift | 5 | 9 |
| Normal drift | 5 | 8 |

Each number is a count of fractional decimal places. It must also work at every finer precision tested through eleven places. We used the [weather report](../penalties/weather.txt) and [stage report](../penalties/stages.txt) to check possible displays. The closed intervals admit two possible pairs of printed thickness errors at ten places and nine at eleven because of ties. All preserve the same direction.

## Two pairs that print identically

| Lower weight | Higher weight | Relative increase rounded to one decimal |
| ---: | ---: | ---: |
| 0.0006604949 | 0.0007697951 | 16.5% |
| 0.0006604851 | 0.0007698049 | 16.6% |

These are constructed values inside the displayed cells. The higher-precision archives resolve the ambiguity. They constrain the increase to between 16.5497407997% and 16.5497408002%, which rounds directly to **16.5%**. Rounding to 16.55% first would lose the distinction.

For positive scores, divide the lowest possible higher-weight score by the highest possible lower-weight score for the lower ratio bound. Reverse those endpoint choices for the upper bound. Subtract one and multiply by 100. We require both limits strictly inside the desired rounding cell. These are limits on what a reader can infer from decimal printing, without any allowance for sampling or model uncertainty.
