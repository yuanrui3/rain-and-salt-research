# Gradual rime removal removes the large collision in the selected cells

Changing one assumption about melting changed what the same saved heat could predict. Under [binary retention](DelayedGrid.md), some input in the selected −4 °C cell must incur at least 176 symbol errors even with a 32-bit boundary grid. Under gradual removal, **every initial heat in that cell gives the same 541 symbols**. The other two selected 32-bit cells also have constant sequences.

At 16 bits some observations can still differ. The counts below cover only the six cells containing the three melt thresholds. They are not bounds for the rest of the grid.

| Air | Binary lower bound, either grid | Variable stamps at 16 bits | First and last (s) | Variable stamps at 32 bits |
|---|---:|---:|---:|---:|
| −2 °C | 131 | 1 | 3720 and 3720 | 0 |
| −3 °C | 166 | 3 | 3430 and 6920 | 0 |
| −4 °C | 176 | 2 | 3030 and 6070 | 0 |

A variable stamp has at least two different attainable symbols. The binary column is a lower bound on worst-case errors for a single decoded sequence. These are different quantities. Under gradual removal the variable count bounds the errors of a midpoint decoder from above. At 16 bits the midpoint fails to reproduce every input exactly in each of the three cells.

## What changed

Write x for the ice thickness just before the pulse, P = 1/15 for the pulse size, a for the cooling magnitude and D for the deposition target. The initial rime fraction at this moment is D(1 − exp(−kx)), where k = 0.23/a. When x > P we retain the fraction (x − P)/x of that rime. We clear it otherwise. The heat update stays unchanged.

The retained rime goes continuously to zero as x approaches P from above. Its derivative for x > P is

    D [k exp(−kx)(1 − P/x) + (1 − exp(−kx)) P/x²].

Both terms are nonnegative. Using exp(−kx) ≤ 1 and 1 − exp(−kx) ≤ kx bounds their sum including D by Dk. Below the threshold the function is zero, so the same slope bound applies across it. This is a constructed control. We do not know which removal law best describes a real deposit.

## Why checking the two ends suffices

Colder inputs form ice earlier and have greater thickness before the pulse. If ice survives, colder inputs retain at least as much rime. If liquid remains, colder inputs refreeze no later. The subsequent depth and rime remain ordered under the common cooling law. The byte maps and the rule suppressing weak coverage or frost preserve that order. Equal endpoint symbols at a timestamp therefore certify the entire cell at that time.

We used rational enclosures for [logarithms](delayed_log.py) and [exponentials](delayed_grid.py), rounding intermediate bounds outward. No symbol decision remained unresolved. The continuous solver independently reproduced all endpoint and midpoint symbols. The enclosure tests include both ends of the cell.

[Plan](DelayedFractionPlan.md) · [Calculation](delayed_fraction.py) · [Results](delayed-fraction.txt). Run `python -B heat-action/delayed_fraction.py`. Each row gives air temperature, bits, cell, number of variable stamps, first and last times and the numbers of differences between the midpoint and the cold and warm endpoints respectively. Times are seconds since the save. A dash means no differences.

[Continuously timed pulses](DelayedTime.md) test whether changing the encoder alone can avoid the binary-rule collision.
