# Bilinear sampling at equal payload

Of 192 cells, 96 touched the stamp. All 768 samples contribute. The [protocol](OffsetFilterPlan.md) compares bounded slopes (S), bounded transverse components (X) and full-range transverse components (U). Each uses two bytes. The four RMS columns measure diffuse contrast. The signed cross term uses squared units.

## Primary evaluation

| Order | Material | Format | Signal | Total error | Interpolation | Storage | Cross term | Min margin |
|---|---|---|---:|---:|---:|---:|---:|---:|
| stamp first | neural | S | 0.000274138546 | 0.000201849759 | 0.000001335554 | 0.000201839575 | 0.000000000002 | 0.656317748765 |
| stamp first | neural | X | 0.000274138546 | 0.000208271821 | 0.000000774762 | 0.000208326798 | -0.000000000024 | 0.656389751589 |
| stamp first | neural | U | 0.000274138546 | 0.000691503826 | 0.000000774762 | 0.000691611144 | -0.000000000149 | 0.655486279240 |
| stamp first | analytic | S | 0.000283716709 | 0.000202407521 | 0.000001405375 | 0.000202436286 | -0.000000000014 | 0.655053608814 |
| stamp first | analytic | X | 0.000283716709 | 0.000203629273 | 0.000000797393 | 0.000203575487 | 0.000000000021 | 0.655451753888 |
| stamp first | analytic | U | 0.000283716709 | 0.000562791755 | 0.000000797393 | 0.000562746362 | 0.000000000050 | 0.655476991339 |
| stamp first | linear | S | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.707106781187 |
| stamp first | linear | X | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.707106781187 |
| stamp first | linear | U | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.707106781187 |
| wash first | neural | S | 0.000349298858 | 0.000207075556 | 0.000001483218 | 0.000207128663 | -0.000000000024 | 0.656317748765 |
| wash first | neural | X | 0.000349298858 | 0.000215118532 | 0.000000926479 | 0.000215131033 | -0.000000000006 | 0.656389751589 |
| wash first | neural | U | 0.000349298858 | 0.000746310745 | 0.000000926479 | 0.000746502851 | -0.000000000288 | 0.655486279240 |
| wash first | analytic | S | 0.000369341083 | 0.000217065088 | 0.000001525996 | 0.000217185129 | -0.000000000054 | 0.655053608814 |
| wash first | analytic | X | 0.000369341083 | 0.000216043102 | 0.000000930820 | 0.000215921506 | 0.000000000052 | 0.655451753888 |
| wash first | analytic | U | 0.000369341083 | 0.000715740853 | 0.000000930820 | 0.000715836775 | -0.000000000138 | 0.655476991339 |
| wash first | linear | S | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.707106781187 |
| wash first | linear | X | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.707106781187 |
| wash first | linear | U | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.707106781187 |

| Order | Material | S below signal and U | Lower error at bounded range |
|---|---|---|---|
| stamp first | neural | yes | S |
| stamp first | analytic | yes | S |
| stamp first | linear | no | tie |
| wash first | neural | yes | S |
| wash first | analytic | yes | X |
| wash first | linear | no | tie |

The neural comparison met the two-order criterion.

## Independent evaluation

| Order | Material | Format | Signal | Total error | Interpolation | Storage | Cross term | Min margin |
|---|---|---|---:|---:|---:|---:|---:|---:|
| stamp first | neural | S | 0.000274138546 | 0.000201849759 | 0.000001335554 | 0.000201839575 | 0.000000000002 | 0.656317748765 |
| stamp first | neural | X | 0.000274138546 | 0.000208271821 | 0.000000774762 | 0.000208326798 | -0.000000000024 | 0.656389751589 |
| stamp first | neural | U | 0.000274138546 | 0.000691503826 | 0.000000774762 | 0.000691611144 | -0.000000000149 | 0.655486279240 |
| stamp first | analytic | S | 0.000283716709 | 0.000202407521 | 0.000001405375 | 0.000202436286 | -0.000000000014 | 0.655053608814 |
| stamp first | analytic | X | 0.000283716709 | 0.000203629273 | 0.000000797393 | 0.000203575487 | 0.000000000021 | 0.655451753888 |
| stamp first | analytic | U | 0.000283716709 | 0.000562791755 | 0.000000797393 | 0.000562746362 | 0.000000000050 | 0.655476991339 |
| stamp first | linear | S | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.707106781187 |
| stamp first | linear | X | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.707106781187 |
| stamp first | linear | U | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.707106781187 |
| wash first | neural | S | 0.000349298858 | 0.000207075556 | 0.000001483218 | 0.000207128663 | -0.000000000024 | 0.656317748765 |
| wash first | neural | X | 0.000349298858 | 0.000215118532 | 0.000000926479 | 0.000215131033 | -0.000000000006 | 0.656389751589 |
| wash first | neural | U | 0.000349298858 | 0.000746310745 | 0.000000926479 | 0.000746502851 | -0.000000000288 | 0.655486279240 |
| wash first | analytic | S | 0.000369341083 | 0.000217065088 | 0.000001525996 | 0.000217185129 | -0.000000000054 | 0.655053608814 |
| wash first | analytic | X | 0.000369341083 | 0.000216043102 | 0.000000930820 | 0.000215921506 | 0.000000000052 | 0.655451753888 |
| wash first | analytic | U | 0.000369341083 | 0.000715740853 | 0.000000930820 | 0.000715836775 | -0.000000000138 | 0.655476991339 |
| wash first | linear | S | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.707106781187 |
| wash first | linear | X | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.707106781187 |
| wash first | linear | U | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.707106781187 |

| Order | Material | S below signal and U | Lower error at bounded range |
|---|---|---|---|
| stamp first | neural | yes | S |
| stamp first | analytic | yes | S |
| stamp first | linear | no | tie |
| wash first | neural | yes | S |
| wash first | analytic | yes | X |
| wash first | linear | no | tie |

The neural comparison met the two-order criterion.

Evaluator decisions differed in 0 of six order and material combinations. This synthetic test does not measure hardware filtering or visibility.

Run `python contact/offset_filter_score.py`.
