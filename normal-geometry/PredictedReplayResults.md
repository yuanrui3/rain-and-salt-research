# Replaying predicted coverage and frost

The [protocol](PredictedReplayPlan.md) uses each prediction’s own coverage. G8 rounds coverage. J8 and J16 retain its source byte. Scores and gaps use millionths. Accuracy requires error below original drift at each weight.

## First reconstruction

| Pairs | Frost | Format | Channel | Weight | Original | Replayed | Error |
|---|---|---|---|---|---:|---:|---:|
| all | byte | G8 | normal | both | 43.763107 | 44.185337 | 1.634470 |
| all | byte | G8 | normal | main | 37.141040 | 37.565520 | 1.894135 |
| all | byte | G8 | roughness | both | 768.994945 | 775.637285 | 26.128191 |
| all | byte | G8 | roughness | main | 660.963601 | 667.660626 | 30.410469 |
| all | byte | J16 | normal | both | 43.763107 | 43.763107 | 0.000000 |
| all | byte | J16 | normal | main | 37.141040 | 37.141040 | 0.000000 |
| all | byte | J16 | roughness | both | 768.994945 | 768.994945 | 0.000000 |
| all | byte | J16 | roughness | main | 660.963601 | 660.963601 | 0.000000 |
| all | byte | J8 | normal | both | 43.763107 | 43.763107 | 0.000000 |
| all | byte | J8 | normal | main | 37.141040 | 37.141040 | 0.000000 |
| all | byte | J8 | roughness | both | 768.994945 | 768.994945 | 0.000000 |
| all | byte | J8 | roughness | main | 660.963601 | 660.963601 | 0.000000 |
| all | continuous | G8 | normal | both | 20.261924 | 44.185337 | 37.387868 |
| all | continuous | G8 | normal | main | 19.866823 | 37.565520 | 31.097174 |
| all | continuous | G8 | roughness | both | 334.263860 | 775.637285 | 681.440638 |
| all | continuous | G8 | roughness | main | 328.187951 | 667.660626 | 576.806936 |
| all | continuous | J16 | normal | both | 20.261924 | 20.272266 | 0.126255 |
| all | continuous | J16 | normal | main | 19.866823 | 19.873786 | 0.131711 |
| all | continuous | J16 | roughness | both | 334.263860 | 334.404944 | 2.255557 |
| all | continuous | J16 | roughness | main | 328.187951 | 328.244255 | 2.443644 |
| all | continuous | J8 | normal | both | 20.261924 | 43.763107 | 37.003445 |
| all | continuous | J8 | normal | main | 19.866823 | 37.141040 | 30.771767 |
| all | continuous | J8 | roughness | both | 334.263860 | 768.994945 | 675.551151 |
| all | continuous | J8 | roughness | main | 328.187951 | 660.963601 | 571.719783 |
| omit30 | byte | G8 | normal | both | 42.752843 | 43.169710 | 1.637586 |
| omit30 | byte | G8 | normal | main | 35.899388 | 36.319802 | 1.898305 |
| omit30 | byte | G8 | roughness | both | 753.793600 | 760.350398 | 26.180552 |
| omit30 | byte | G8 | roughness | main | 642.477015 | 649.102575 | 30.479845 |
| omit30 | byte | J16 | normal | both | 42.752843 | 42.752843 | 0.000000 |
| omit30 | byte | J16 | normal | main | 35.899388 | 35.899388 | 0.000000 |
| omit30 | byte | J16 | roughness | both | 753.793600 | 753.793600 | 0.000000 |
| omit30 | byte | J16 | roughness | main | 642.477015 | 642.477015 | 0.000000 |
| omit30 | byte | J8 | normal | both | 42.752843 | 42.752843 | 0.000000 |
| omit30 | byte | J8 | normal | main | 35.899388 | 35.899388 | 0.000000 |
| omit30 | byte | J8 | roughness | both | 753.793600 | 753.793600 | 0.000000 |
| omit30 | byte | J8 | roughness | main | 642.477015 | 642.477015 | 0.000000 |
| omit30 | continuous | G8 | normal | both | 18.803308 | 43.169710 | 37.430475 |
| omit30 | continuous | G8 | normal | main | 19.112540 | 36.319802 | 30.881347 |
| omit30 | continuous | G8 | roughness | both | 310.447819 | 760.350398 | 682.460131 |
| omit30 | continuous | G8 | roughness | main | 315.820795 | 649.102575 | 574.080478 |
| omit30 | continuous | J16 | normal | both | 18.803308 | 18.824688 | 0.124128 |
| omit30 | continuous | J16 | normal | main | 19.112540 | 19.126889 | 0.129874 |
| omit30 | continuous | J16 | roughness | both | 310.447819 | 310.759993 | 2.228299 |
| omit30 | continuous | J16 | roughness | main | 315.820795 | 315.991336 | 2.421357 |
| omit30 | continuous | J8 | normal | both | 18.803308 | 42.752843 | 37.048881 |
| omit30 | continuous | J8 | normal | main | 19.112540 | 35.899388 | 30.562653 |
| omit30 | continuous | J8 | roughness | both | 310.447819 | 753.793600 | 676.610086 |
| omit30 | continuous | J8 | roughness | main | 315.820795 | 642.477015 | 569.088278 |

| Pairs | Frost | Format | Channel | Original gap | Replayed gap | Original | Replayed | main | both |
|---|---|---|---|---:|---:|---|---|---|---|
| all | byte | G8 | normal | 6.622067 | 6.619817 | increase | increase | yes | yes |
| all | byte | G8 | roughness | 108.031344 | 107.976658 | increase | increase | yes | yes |
| all | byte | J16 | normal | 6.622067 | 6.622067 | increase | increase | yes | yes |
| all | byte | J16 | roughness | 108.031344 | 108.031344 | increase | increase | yes | yes |
| all | byte | J8 | normal | 6.622067 | 6.622067 | increase | increase | yes | yes |
| all | byte | J8 | roughness | 108.031344 | 108.031344 | increase | increase | yes | yes |
| all | continuous | G8 | normal | 0.395102 | 6.619817 | increase | increase | no | no |
| all | continuous | G8 | roughness | 6.075908 | 107.976658 | increase | increase | no | no |
| all | continuous | J16 | normal | 0.395102 | 0.398480 | increase | increase | yes | yes |
| all | continuous | J16 | roughness | 6.075908 | 6.160689 | increase | increase | yes | yes |
| all | continuous | J8 | normal | 0.395102 | 6.622067 | increase | increase | no | no |
| all | continuous | J8 | roughness | 6.075908 | 108.031344 | increase | increase | no | no |
| omit30 | byte | G8 | normal | 6.853454 | 6.849908 | increase | increase | yes | yes |
| omit30 | byte | G8 | roughness | 111.316584 | 111.247823 | increase | increase | yes | yes |
| omit30 | byte | J16 | normal | 6.853454 | 6.853454 | increase | increase | yes | yes |
| omit30 | byte | J16 | roughness | 111.316584 | 111.316584 | increase | increase | yes | yes |
| omit30 | byte | J8 | normal | 6.853454 | 6.853454 | increase | increase | yes | yes |
| omit30 | byte | J8 | roughness | 111.316584 | 111.316584 | increase | increase | yes | yes |
| omit30 | continuous | G8 | normal | -0.309232 | 6.849908 | decrease | increase | no | no |
| omit30 | continuous | G8 | roughness | -5.372976 | 111.247823 | decrease | increase | no | no |
| omit30 | continuous | J16 | normal | -0.309232 | -0.302201 | decrease | decrease | yes | yes |
| omit30 | continuous | J16 | roughness | -5.372976 | -5.231343 | decrease | decrease | yes | yes |
| omit30 | continuous | J8 | normal | -0.309232 | 6.853454 | decrease | increase | no | no |
| omit30 | continuous | J8 | roughness | -5.372976 | 111.316584 | decrease | increase | no | no |

This reconstruction met the joint G8 criterion.

## Second reconstruction

| Pairs | Frost | Format | Channel | Weight | Original | Replayed | Error |
|---|---|---|---|---|---:|---:|---:|
| all | byte | G8 | normal | both | 43.763107 | 44.185337 | 1.634470 |
| all | byte | G8 | normal | main | 37.141040 | 37.565520 | 1.894135 |
| all | byte | G8 | roughness | both | 768.994945 | 775.637285 | 26.128191 |
| all | byte | G8 | roughness | main | 660.963601 | 667.660626 | 30.410469 |
| all | byte | J16 | normal | both | 43.763107 | 43.763107 | 0.000000 |
| all | byte | J16 | normal | main | 37.141040 | 37.141040 | 0.000000 |
| all | byte | J16 | roughness | both | 768.994945 | 768.994945 | 0.000000 |
| all | byte | J16 | roughness | main | 660.963601 | 660.963601 | 0.000000 |
| all | byte | J8 | normal | both | 43.763107 | 43.763107 | 0.000000 |
| all | byte | J8 | normal | main | 37.141040 | 37.141040 | 0.000000 |
| all | byte | J8 | roughness | both | 768.994945 | 768.994945 | 0.000000 |
| all | byte | J8 | roughness | main | 660.963601 | 660.963601 | 0.000000 |
| all | continuous | G8 | normal | both | 20.261924 | 44.185337 | 37.387868 |
| all | continuous | G8 | normal | main | 19.866823 | 37.565520 | 31.097174 |
| all | continuous | G8 | roughness | both | 334.263860 | 775.637285 | 681.440638 |
| all | continuous | G8 | roughness | main | 328.187951 | 667.660626 | 576.806936 |
| all | continuous | J16 | normal | both | 20.261924 | 20.272266 | 0.126255 |
| all | continuous | J16 | normal | main | 19.866823 | 19.873786 | 0.131711 |
| all | continuous | J16 | roughness | both | 334.263860 | 334.404944 | 2.255557 |
| all | continuous | J16 | roughness | main | 328.187951 | 328.244255 | 2.443644 |
| all | continuous | J8 | normal | both | 20.261924 | 43.763107 | 37.003445 |
| all | continuous | J8 | normal | main | 19.866823 | 37.141040 | 30.771767 |
| all | continuous | J8 | roughness | both | 334.263860 | 768.994945 | 675.551151 |
| all | continuous | J8 | roughness | main | 328.187951 | 660.963601 | 571.719783 |
| omit30 | byte | G8 | normal | both | 42.752843 | 43.169710 | 1.637586 |
| omit30 | byte | G8 | normal | main | 35.899388 | 36.319802 | 1.898305 |
| omit30 | byte | G8 | roughness | both | 753.793600 | 760.350398 | 26.180552 |
| omit30 | byte | G8 | roughness | main | 642.477015 | 649.102575 | 30.479845 |
| omit30 | byte | J16 | normal | both | 42.752843 | 42.752843 | 0.000000 |
| omit30 | byte | J16 | normal | main | 35.899388 | 35.899388 | 0.000000 |
| omit30 | byte | J16 | roughness | both | 753.793600 | 753.793600 | 0.000000 |
| omit30 | byte | J16 | roughness | main | 642.477015 | 642.477015 | 0.000000 |
| omit30 | byte | J8 | normal | both | 42.752843 | 42.752843 | 0.000000 |
| omit30 | byte | J8 | normal | main | 35.899388 | 35.899388 | 0.000000 |
| omit30 | byte | J8 | roughness | both | 753.793600 | 753.793600 | 0.000000 |
| omit30 | byte | J8 | roughness | main | 642.477015 | 642.477015 | 0.000000 |
| omit30 | continuous | G8 | normal | both | 18.803308 | 43.169710 | 37.430475 |
| omit30 | continuous | G8 | normal | main | 19.112540 | 36.319802 | 30.881347 |
| omit30 | continuous | G8 | roughness | both | 310.447819 | 760.350398 | 682.460131 |
| omit30 | continuous | G8 | roughness | main | 315.820795 | 649.102575 | 574.080478 |
| omit30 | continuous | J16 | normal | both | 18.803308 | 18.824688 | 0.124128 |
| omit30 | continuous | J16 | normal | main | 19.112540 | 19.126889 | 0.129874 |
| omit30 | continuous | J16 | roughness | both | 310.447819 | 310.759993 | 2.228299 |
| omit30 | continuous | J16 | roughness | main | 315.820795 | 315.991336 | 2.421357 |
| omit30 | continuous | J8 | normal | both | 18.803308 | 42.752843 | 37.048881 |
| omit30 | continuous | J8 | normal | main | 19.112540 | 35.899388 | 30.562653 |
| omit30 | continuous | J8 | roughness | both | 310.447819 | 753.793600 | 676.610086 |
| omit30 | continuous | J8 | roughness | main | 315.820795 | 642.477015 | 569.088278 |

| Pairs | Frost | Format | Channel | Original gap | Replayed gap | Original | Replayed | main | both |
|---|---|---|---|---:|---:|---|---|---|---|
| all | byte | G8 | normal | 6.622067 | 6.619817 | increase | increase | yes | yes |
| all | byte | G8 | roughness | 108.031344 | 107.976658 | increase | increase | yes | yes |
| all | byte | J16 | normal | 6.622067 | 6.622067 | increase | increase | yes | yes |
| all | byte | J16 | roughness | 108.031344 | 108.031344 | increase | increase | yes | yes |
| all | byte | J8 | normal | 6.622067 | 6.622067 | increase | increase | yes | yes |
| all | byte | J8 | roughness | 108.031344 | 108.031344 | increase | increase | yes | yes |
| all | continuous | G8 | normal | 0.395102 | 6.619817 | increase | increase | no | no |
| all | continuous | G8 | roughness | 6.075908 | 107.976658 | increase | increase | no | no |
| all | continuous | J16 | normal | 0.395102 | 0.398480 | increase | increase | yes | yes |
| all | continuous | J16 | roughness | 6.075908 | 6.160689 | increase | increase | yes | yes |
| all | continuous | J8 | normal | 0.395102 | 6.622067 | increase | increase | no | no |
| all | continuous | J8 | roughness | 6.075908 | 108.031344 | increase | increase | no | no |
| omit30 | byte | G8 | normal | 6.853454 | 6.849908 | increase | increase | yes | yes |
| omit30 | byte | G8 | roughness | 111.316584 | 111.247823 | increase | increase | yes | yes |
| omit30 | byte | J16 | normal | 6.853454 | 6.853454 | increase | increase | yes | yes |
| omit30 | byte | J16 | roughness | 111.316584 | 111.316584 | increase | increase | yes | yes |
| omit30 | byte | J8 | normal | 6.853454 | 6.853454 | increase | increase | yes | yes |
| omit30 | byte | J8 | roughness | 111.316584 | 111.316584 | increase | increase | yes | yes |
| omit30 | continuous | G8 | normal | -0.309232 | 6.849908 | decrease | increase | no | no |
| omit30 | continuous | G8 | roughness | -5.372976 | 111.247823 | decrease | increase | no | no |
| omit30 | continuous | J16 | normal | -0.309232 | -0.302201 | decrease | decrease | yes | yes |
| omit30 | continuous | J16 | roughness | -5.372976 | -5.231343 | decrease | decrease | yes | yes |
| omit30 | continuous | J8 | normal | -0.309232 | 6.853454 | decrease | increase | no | no |
| omit30 | continuous | J8 | roughness | -5.372976 | 111.316584 | decrease | increase | no | no |

This reconstruction met the joint G8 criterion.

Decision sets differed in 0 of 24 comparisons. The first path is primary.

## Record checks

| Source | Distinct bytes | Sharing a code | Plateau pairs | Distinct support pairs |
|---|---:|---:|---:|---:|
| Observed | 90 | 36 | 72 | 70 |
| Complete | 256 | 87 | 175 | 230 |

| Weight | Frost | Format | Record disagreements out of 656 |
|---|---|---|---:|
| both | byte | G8 | 0 |
| both | byte | J16 | 0 |
| both | byte | J8 | 0 |
| both | continuous | G8 | 0 |
| both | continuous | J16 | 0 |
| both | continuous | J8 | 0 |
| main | byte | G8 | 0 |
| main | byte | J16 | 0 |
| main | byte | J8 | 0 |
| main | continuous | G8 | 0 |
| main | continuous | J16 | 0 |
| main | continuous | J8 | 0 |

| Path | Weight | Legacy frost differences out of 656 |
|---|---|---:|
| First | both | 0 |
| First | main | 0 |
| Second | both | 0 |
| Second | main | 0 |

Maximum absolute component errors with byte frost, in native units.

| Path | Weight | Format | Normal | Roughness |
|---|---|---|---:|---:|
| First | both | J16 | 0.000000e+00 | 0.000000e+00 |
| First | both | J8 | 0.000000e+00 | 0.000000e+00 |
| First | main | J16 | 0.000000e+00 | 0.000000e+00 |
| First | main | J8 | 0.000000e+00 | 0.000000e+00 |
| Second | both | J16 | 0.000000e+00 | 0.000000e+00 |
| Second | both | J8 | 0.000000e+00 | 0.000000e+00 |
| Second | main | J16 | 0.000000e+00 | 0.000000e+00 |
| Second | main | J8 | 0.000000e+00 | 0.000000e+00 |

## Change in G8 error with byte frost

First path, all pairs. Differences use displayed values. The targets change too.

| Channel | Weight | Reference | Predicted | Difference |
|---|---|---:|---:|---:|
| normal | both | 0.026885 | 1.634470 | 1.607585 |
| normal | main | 0.020992 | 1.894135 | 1.873143 |
| roughness | both | 0.435092 | 26.128191 | 25.693099 |
| roughness | main | 0.341304 | 30.410469 | 30.069165 |

## Joint byte checks

Each row checks 656 records. A mismatch compares both bytes with the exact prediction formula. A mixed record uses reference coverage and may differ by design. Indices start at zero.

| Path | Weight | Source | Distinct | Invalid | First invalid | Mismatch | First mismatch |
|---|---|---|---:|---:|---:|---:|---:|
| First | both | predicted | 225 | 0 | - | 0 | - |
| First | both | mixed | 205 | 0 | - | 123 | 52 |
| First | main | predicted | 211 | 0 | - | 0 | - |
| First | main | mixed | 194 | 0 | - | 125 | 0 |
| Second | both | predicted | 225 | 0 | - | 0 | - |
| Second | both | mixed | 205 | 0 | - | 123 | 52 |
| Second | main | predicted | 211 | 0 | - | 0 | - |
| Second | main | mixed | 194 | 0 | - | 125 | 0 |

| Path | Weight | Schedule changes in predicted coverage byte out of 328 |
|---|---|---:|
| First | both | 37 |
| First | main | 32 |
| Second | both | 37 |
| Second | main | 32 |

The records reconstruct fixed-site material inputs. They cannot resume simulation. Run `python normal-geometry/predicted_replay_score.py`.
