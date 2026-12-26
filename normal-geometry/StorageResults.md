# Two-byte normals and weather-order drift

The [protocol](StoragePlan.md) uses S for bounded slopes, X for bounded transverse components and U for full-range components. RMS and signed gaps are in millionths of unit diffuse response. Lost and added counts use the vector threshold. The last two decision columns require error below signal in each arm.

## First reconstruction

| Pairs | Frost | Format | Weight | Original | Stored | Error | Lost | Added | Pair-sites |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| all | byte | S | both | 43.817429 | 164.173580 | 157.214226 | 630 | 0 | 2624 |
| omit30 | byte | S | both | 42.492630 | 161.667399 | 154.725732 | 620 | 0 | 2608 |
| all | byte | X | both | 43.817429 | 162.514216 | 156.410598 | 632 | 0 | 2624 |
| omit30 | byte | X | both | 42.492630 | 159.971019 | 153.903680 | 622 | 0 | 2608 |
| all | byte | U | both | 43.817429 | 353.881163 | 351.925746 | 728 | 0 | 2624 |
| omit30 | byte | U | both | 42.492630 | 341.427067 | 339.274762 | 715 | 0 | 2608 |
| all | continuous | S | both | 20.785076 | 155.001764 | 154.677477 | 1492 | 0 | 2624 |
| omit30 | continuous | S | both | 18.826207 | 152.285852 | 152.368625 | 1481 | 0 | 2608 |
| all | continuous | X | both | 20.785076 | 155.121865 | 155.080175 | 1492 | 0 | 2624 |
| omit30 | continuous | X | both | 18.826207 | 152.407955 | 152.779231 | 1481 | 0 | 2608 |
| all | continuous | U | both | 20.785076 | 330.926457 | 330.217010 | 1581 | 0 | 2624 |
| omit30 | continuous | U | both | 18.826207 | 317.421558 | 316.608129 | 1568 | 0 | 2608 |
| all | byte | S | main | 37.118579 | 151.164170 | 145.359778 | 491 | 0 | 2624 |
| omit30 | byte | S | main | 35.498156 | 148.353705 | 142.587513 | 481 | 0 | 2608 |
| all | byte | X | main | 37.118579 | 150.629748 | 144.719397 | 492 | 0 | 2624 |
| omit30 | byte | X | main | 35.498156 | 147.805095 | 141.930170 | 482 | 0 | 2608 |
| all | byte | U | main | 37.118579 | 326.423051 | 326.675382 | 574 | 0 | 2624 |
| omit30 | byte | U | main | 35.498156 | 312.694695 | 312.837524 | 561 | 0 | 2608 |
| all | continuous | S | main | 20.111564 | 142.521758 | 142.564525 | 1516 | 0 | 2624 |
| omit30 | continuous | S | main | 18.958665 | 141.578062 | 141.534242 | 1502 | 0 | 2608 |
| all | continuous | X | main | 20.111564 | 146.021780 | 146.057421 | 1510 | 0 | 2624 |
| omit30 | continuous | X | main | 18.958665 | 145.122092 | 145.073174 | 1496 | 0 | 2608 |
| all | continuous | U | main | 20.111564 | 335.669322 | 334.621228 | 1580 | 0 | 2624 |
| omit30 | continuous | U | main | 18.958665 | 322.393262 | 321.264870 | 1567 | 0 | 2608 |

| Pairs | Frost | Format | Original gap | Stored gap | Original | Stored | main | both |
|---|---|---|---:|---:|---|---|---|---|
| all | byte | S | 6.698851 | 13.009410 | increase | increase | no | no |
| all | byte | X | 6.698851 | 11.884468 | increase | increase | no | no |
| all | byte | U | 6.698851 | 27.458112 | increase | increase | no | no |
| all | continuous | S | 0.673512 | 12.480006 | increase | increase | no | no |
| all | continuous | X | 0.673512 | 9.100085 | increase | increase | no | no |
| all | continuous | U | 0.673512 | -4.742865 | increase | decrease | no | no |
| omit30 | byte | S | 6.994474 | 13.313694 | increase | increase | no | no |
| omit30 | byte | X | 6.994474 | 12.165925 | increase | increase | no | no |
| omit30 | byte | U | 6.994474 | 28.732372 | increase | increase | no | no |
| omit30 | continuous | S | -0.132458 | 10.707790 | decrease | increase | no | no |
| omit30 | continuous | X | -0.132458 | 7.285863 | decrease | increase | no | no |
| omit30 | continuous | U | -0.132458 | -4.971704 | decrease | decrease | no | no |

This reconstruction missed the joint criterion.

## Second reconstruction

| Pairs | Frost | Format | Weight | Original | Stored | Error | Lost | Added | Pair-sites |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| all | byte | S | both | 43.817429 | 164.173580 | 157.214226 | 630 | 0 | 2624 |
| omit30 | byte | S | both | 42.492630 | 161.667399 | 154.725732 | 620 | 0 | 2608 |
| all | byte | X | both | 43.817429 | 162.514216 | 156.410598 | 632 | 0 | 2624 |
| omit30 | byte | X | both | 42.492630 | 159.971019 | 153.903680 | 622 | 0 | 2608 |
| all | byte | U | both | 43.817429 | 353.881163 | 351.925746 | 728 | 0 | 2624 |
| omit30 | byte | U | both | 42.492630 | 341.427067 | 339.274762 | 715 | 0 | 2608 |
| all | continuous | S | both | 20.785076 | 155.001764 | 154.677477 | 1492 | 0 | 2624 |
| omit30 | continuous | S | both | 18.826207 | 152.285852 | 152.368625 | 1481 | 0 | 2608 |
| all | continuous | X | both | 20.785076 | 155.121865 | 155.080175 | 1492 | 0 | 2624 |
| omit30 | continuous | X | both | 18.826207 | 152.407955 | 152.779231 | 1481 | 0 | 2608 |
| all | continuous | U | both | 20.785076 | 330.926457 | 330.217010 | 1581 | 0 | 2624 |
| omit30 | continuous | U | both | 18.826207 | 317.421558 | 316.608129 | 1568 | 0 | 2608 |
| all | byte | S | main | 37.118579 | 151.164170 | 145.359778 | 491 | 0 | 2624 |
| omit30 | byte | S | main | 35.498156 | 148.353705 | 142.587513 | 481 | 0 | 2608 |
| all | byte | X | main | 37.118579 | 150.629748 | 144.719397 | 492 | 0 | 2624 |
| omit30 | byte | X | main | 35.498156 | 147.805095 | 141.930170 | 482 | 0 | 2608 |
| all | byte | U | main | 37.118579 | 326.423051 | 326.675382 | 574 | 0 | 2624 |
| omit30 | byte | U | main | 35.498156 | 312.694695 | 312.837524 | 561 | 0 | 2608 |
| all | continuous | S | main | 20.111564 | 142.521758 | 142.564525 | 1516 | 0 | 2624 |
| omit30 | continuous | S | main | 18.958665 | 141.578062 | 141.534242 | 1502 | 0 | 2608 |
| all | continuous | X | main | 20.111564 | 146.021780 | 146.057421 | 1510 | 0 | 2624 |
| omit30 | continuous | X | main | 18.958665 | 145.122092 | 145.073174 | 1496 | 0 | 2608 |
| all | continuous | U | main | 20.111564 | 335.669322 | 334.621228 | 1580 | 0 | 2624 |
| omit30 | continuous | U | main | 18.958665 | 322.393262 | 321.264870 | 1567 | 0 | 2608 |

| Pairs | Frost | Format | Original gap | Stored gap | Original | Stored | main | both |
|---|---|---|---:|---:|---|---|---|---|
| all | byte | S | 6.698851 | 13.009410 | increase | increase | no | no |
| all | byte | X | 6.698851 | 11.884468 | increase | increase | no | no |
| all | byte | U | 6.698851 | 27.458112 | increase | increase | no | no |
| all | continuous | S | 0.673512 | 12.480006 | increase | increase | no | no |
| all | continuous | X | 0.673512 | 9.100085 | increase | increase | no | no |
| all | continuous | U | 0.673512 | -4.742865 | increase | decrease | no | no |
| omit30 | byte | S | 6.994474 | 13.313694 | increase | increase | no | no |
| omit30 | byte | X | 6.994474 | 12.165925 | increase | increase | no | no |
| omit30 | byte | U | 6.994474 | 28.732372 | increase | increase | no | no |
| omit30 | continuous | S | -0.132458 | 10.707790 | decrease | increase | no | no |
| omit30 | continuous | X | -0.132458 | 7.285863 | decrease | increase | no | no |
| omit30 | continuous | U | -0.132458 | -4.971704 | decrease | decrease | no | no |

This reconstruction missed the joint criterion.

Decision sets differed in 0 of 12 comparisons. The first reconstruction is primary.

| Frost | Format | Weight | Word differences | Words |
|---|---|---|---:|---:|
| byte | S | both | 0 | 10496 |
| byte | X | both | 0 | 10496 |
| byte | U | both | 0 | 10496 |
| continuous | S | both | 0 | 10496 |
| continuous | X | both | 0 | 10496 |
| continuous | U | both | 0 | 10496 |
| byte | S | main | 0 | 10496 |
| byte | X | main | 0 | 10496 |
| byte | U | main | 0 | 10496 |
| continuous | S | main | 0 | 10496 |
| continuous | X | main | 0 | 10496 |
| continuous | U | main | 0 | 10496 |

These synthetic comparisons assess drift retention only. Run `python normal-geometry/storage_score.py`.
