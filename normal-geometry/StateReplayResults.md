# Replaying frost and coverage at fixed sites

The [protocol](StateReplayPlan.md) retains reference coverage. G8 rounds that coverage, J8 and J16 retain its source byte. RMS and higher-minus-lower gaps are in millionths. The accuracy tests require error below original drift at each weight.

## First reconstruction

| Pairs | Frost | Format | Channel | Weight | Original | Replayed | Error |
|---|---|---|---|---|---:|---:|---:|
| all | byte | G8 | normal | both | 43.817429 | 43.818443 | 0.026885 |
| all | byte | G8 | normal | main | 37.118579 | 37.122666 | 0.020992 |
| all | byte | G8 | roughness | both | 769.804212 | 769.824401 | 0.435092 |
| all | byte | G8 | roughness | main | 660.494143 | 660.560856 | 0.341304 |
| all | byte | J16 | normal | both | 43.817429 | 43.817429 | 0.000000 |
| all | byte | J16 | normal | main | 37.118579 | 37.118579 | 0.000000 |
| all | byte | J16 | roughness | both | 769.804212 | 769.804212 | 0.000000 |
| all | byte | J16 | roughness | main | 660.494143 | 660.494143 | 0.000000 |
| all | byte | J8 | normal | both | 43.817429 | 43.817429 | 0.000000 |
| all | byte | J8 | normal | main | 37.118579 | 37.118579 | 0.000000 |
| all | byte | J8 | roughness | both | 769.804212 | 769.804212 | 0.000000 |
| all | byte | J8 | roughness | main | 660.494143 | 660.494143 | 0.000000 |
| all | continuous | G8 | normal | both | 20.785076 | 43.818443 | 36.989698 |
| all | continuous | G8 | normal | main | 20.111564 | 37.122666 | 30.770366 |
| all | continuous | G8 | roughness | both | 342.774908 | 769.824401 | 675.348431 |
| all | continuous | G8 | roughness | main | 332.406148 | 660.560856 | 571.692861 |
| all | continuous | J16 | normal | both | 20.785076 | 20.796634 | 0.126277 |
| all | continuous | J16 | normal | main | 20.111564 | 20.119548 | 0.131701 |
| all | continuous | J16 | roughness | both | 342.774908 | 342.931868 | 2.255873 |
| all | continuous | J16 | roughness | main | 332.406148 | 332.475211 | 2.443556 |
| all | continuous | J8 | normal | both | 20.785076 | 43.817429 | 36.991512 |
| all | continuous | J8 | normal | main | 20.111564 | 37.118579 | 30.767833 |
| all | continuous | J8 | roughness | both | 342.774908 | 769.804212 | 675.370654 |
| all | continuous | J8 | roughness | main | 332.406148 | 660.494143 | 571.650462 |
| omit30 | byte | G8 | normal | both | 42.492630 | 42.492079 | 0.026262 |
| omit30 | byte | G8 | normal | main | 35.498156 | 35.500538 | 0.020146 |
| omit30 | byte | G8 | roughness | both | 750.059363 | 750.057084 | 0.426048 |
| omit30 | byte | G8 | roughness | main | 636.619084 | 636.661478 | 0.329019 |
| omit30 | byte | J16 | normal | both | 42.492630 | 42.492630 | 0.000000 |
| omit30 | byte | J16 | normal | main | 35.498156 | 35.498156 | 0.000000 |
| omit30 | byte | J16 | roughness | both | 750.059363 | 750.059363 | 0.000000 |
| omit30 | byte | J16 | roughness | main | 636.619084 | 636.619084 | 0.000000 |
| omit30 | byte | J8 | normal | both | 42.492630 | 42.492630 | 0.000000 |
| omit30 | byte | J8 | normal | main | 35.498156 | 35.498156 | 0.000000 |
| omit30 | byte | J8 | roughness | both | 750.059363 | 750.059363 | 0.000000 |
| omit30 | byte | J8 | roughness | main | 636.619084 | 636.619084 | 0.000000 |
| omit30 | continuous | G8 | normal | both | 18.826207 | 42.492079 | 37.032898 |
| omit30 | continuous | G8 | normal | main | 18.958665 | 35.500538 | 30.557524 |
| omit30 | continuous | G8 | roughness | both | 311.296499 | 750.057084 | 676.375815 |
| omit30 | continuous | G8 | roughness | main | 313.925763 | 636.661478 | 569.010058 |
| omit30 | continuous | J16 | normal | both | 18.826207 | 18.850888 | 0.124149 |
| omit30 | continuous | J16 | normal | main | 18.958665 | 18.975942 | 0.129859 |
| omit30 | continuous | J16 | roughness | both | 311.296499 | 311.653683 | 2.228589 |
| omit30 | continuous | J16 | roughness | main | 313.925763 | 314.135464 | 2.421204 |
| omit30 | continuous | J8 | normal | both | 18.826207 | 42.492630 | 37.035092 |
| omit30 | continuous | J8 | normal | main | 18.958665 | 35.498156 | 30.555818 |
| omit30 | continuous | J8 | roughness | both | 311.296499 | 750.059363 | 676.403381 |
| omit30 | continuous | J8 | roughness | main | 313.925763 | 636.619084 | 568.979015 |

| Pairs | Frost | Format | Channel | Original gap | Replayed gap | Original | Replayed | main | both |
|---|---|---|---|---:|---:|---|---|---|---|
| all | byte | G8 | normal | 6.698851 | 6.695777 | increase | increase | yes | yes |
| all | byte | G8 | roughness | 109.310069 | 109.263545 | increase | increase | yes | yes |
| all | byte | J16 | normal | 6.698851 | 6.698851 | increase | increase | yes | yes |
| all | byte | J16 | roughness | 109.310069 | 109.310069 | increase | increase | yes | yes |
| all | byte | J8 | normal | 6.698851 | 6.698851 | increase | increase | yes | yes |
| all | byte | J8 | roughness | 109.310069 | 109.310069 | increase | increase | yes | yes |
| all | continuous | G8 | normal | 0.673512 | 6.695777 | increase | increase | no | no |
| all | continuous | G8 | roughness | 10.368760 | 109.263545 | increase | increase | no | no |
| all | continuous | J16 | normal | 0.673512 | 0.677086 | increase | increase | yes | yes |
| all | continuous | J16 | roughness | 10.368760 | 10.456657 | increase | increase | yes | yes |
| all | continuous | J8 | normal | 0.673512 | 6.698851 | increase | increase | no | no |
| all | continuous | J8 | roughness | 10.368760 | 109.310069 | increase | increase | no | no |
| omit30 | byte | G8 | normal | 6.994474 | 6.991540 | increase | increase | yes | yes |
| omit30 | byte | G8 | roughness | 113.440279 | 113.395606 | increase | increase | yes | yes |
| omit30 | byte | J16 | normal | 6.994474 | 6.994474 | increase | increase | yes | yes |
| omit30 | byte | J16 | roughness | 113.440279 | 113.440279 | increase | increase | yes | yes |
| omit30 | byte | J8 | normal | 6.994474 | 6.994474 | increase | increase | yes | yes |
| omit30 | byte | J8 | roughness | 113.440279 | 113.440279 | increase | increase | yes | yes |
| omit30 | continuous | G8 | normal | -0.132458 | 6.991540 | decrease | increase | no | no |
| omit30 | continuous | G8 | roughness | -2.629264 | 113.395606 | decrease | increase | no | no |
| omit30 | continuous | J16 | normal | -0.132458 | -0.125054 | decrease | decrease | yes | yes |
| omit30 | continuous | J16 | roughness | -2.629264 | -2.481781 | decrease | decrease | yes | yes |
| omit30 | continuous | J8 | normal | -0.132458 | 6.994474 | decrease | increase | no | no |
| omit30 | continuous | J8 | roughness | -2.629264 | 113.440279 | decrease | increase | no | no |

This reconstruction met the joint G8 criterion.

## Second reconstruction

| Pairs | Frost | Format | Channel | Weight | Original | Replayed | Error |
|---|---|---|---|---|---:|---:|---:|
| all | byte | G8 | normal | both | 43.817429 | 43.818443 | 0.026885 |
| all | byte | G8 | normal | main | 37.118579 | 37.122666 | 0.020992 |
| all | byte | G8 | roughness | both | 769.804212 | 769.824401 | 0.435092 |
| all | byte | G8 | roughness | main | 660.494143 | 660.560856 | 0.341304 |
| all | byte | J16 | normal | both | 43.817429 | 43.817429 | 0.000000 |
| all | byte | J16 | normal | main | 37.118579 | 37.118579 | 0.000000 |
| all | byte | J16 | roughness | both | 769.804212 | 769.804212 | 0.000000 |
| all | byte | J16 | roughness | main | 660.494143 | 660.494143 | 0.000000 |
| all | byte | J8 | normal | both | 43.817429 | 43.817429 | 0.000000 |
| all | byte | J8 | normal | main | 37.118579 | 37.118579 | 0.000000 |
| all | byte | J8 | roughness | both | 769.804212 | 769.804212 | 0.000000 |
| all | byte | J8 | roughness | main | 660.494143 | 660.494143 | 0.000000 |
| all | continuous | G8 | normal | both | 20.785076 | 43.818443 | 36.989698 |
| all | continuous | G8 | normal | main | 20.111564 | 37.122666 | 30.770366 |
| all | continuous | G8 | roughness | both | 342.774908 | 769.824401 | 675.348431 |
| all | continuous | G8 | roughness | main | 332.406148 | 660.560856 | 571.692861 |
| all | continuous | J16 | normal | both | 20.785076 | 20.796634 | 0.126277 |
| all | continuous | J16 | normal | main | 20.111564 | 20.119548 | 0.131701 |
| all | continuous | J16 | roughness | both | 342.774908 | 342.931868 | 2.255873 |
| all | continuous | J16 | roughness | main | 332.406148 | 332.475211 | 2.443556 |
| all | continuous | J8 | normal | both | 20.785076 | 43.817429 | 36.991512 |
| all | continuous | J8 | normal | main | 20.111564 | 37.118579 | 30.767833 |
| all | continuous | J8 | roughness | both | 342.774908 | 769.804212 | 675.370654 |
| all | continuous | J8 | roughness | main | 332.406148 | 660.494143 | 571.650462 |
| omit30 | byte | G8 | normal | both | 42.492630 | 42.492079 | 0.026262 |
| omit30 | byte | G8 | normal | main | 35.498156 | 35.500538 | 0.020146 |
| omit30 | byte | G8 | roughness | both | 750.059363 | 750.057084 | 0.426048 |
| omit30 | byte | G8 | roughness | main | 636.619084 | 636.661478 | 0.329019 |
| omit30 | byte | J16 | normal | both | 42.492630 | 42.492630 | 0.000000 |
| omit30 | byte | J16 | normal | main | 35.498156 | 35.498156 | 0.000000 |
| omit30 | byte | J16 | roughness | both | 750.059363 | 750.059363 | 0.000000 |
| omit30 | byte | J16 | roughness | main | 636.619084 | 636.619084 | 0.000000 |
| omit30 | byte | J8 | normal | both | 42.492630 | 42.492630 | 0.000000 |
| omit30 | byte | J8 | normal | main | 35.498156 | 35.498156 | 0.000000 |
| omit30 | byte | J8 | roughness | both | 750.059363 | 750.059363 | 0.000000 |
| omit30 | byte | J8 | roughness | main | 636.619084 | 636.619084 | 0.000000 |
| omit30 | continuous | G8 | normal | both | 18.826207 | 42.492079 | 37.032898 |
| omit30 | continuous | G8 | normal | main | 18.958665 | 35.500538 | 30.557524 |
| omit30 | continuous | G8 | roughness | both | 311.296499 | 750.057084 | 676.375815 |
| omit30 | continuous | G8 | roughness | main | 313.925763 | 636.661478 | 569.010058 |
| omit30 | continuous | J16 | normal | both | 18.826207 | 18.850888 | 0.124149 |
| omit30 | continuous | J16 | normal | main | 18.958665 | 18.975942 | 0.129859 |
| omit30 | continuous | J16 | roughness | both | 311.296499 | 311.653683 | 2.228589 |
| omit30 | continuous | J16 | roughness | main | 313.925763 | 314.135464 | 2.421204 |
| omit30 | continuous | J8 | normal | both | 18.826207 | 42.492630 | 37.035092 |
| omit30 | continuous | J8 | normal | main | 18.958665 | 35.498156 | 30.555818 |
| omit30 | continuous | J8 | roughness | both | 311.296499 | 750.059363 | 676.403381 |
| omit30 | continuous | J8 | roughness | main | 313.925763 | 636.619084 | 568.979015 |

| Pairs | Frost | Format | Channel | Original gap | Replayed gap | Original | Replayed | main | both |
|---|---|---|---|---:|---:|---|---|---|---|
| all | byte | G8 | normal | 6.698851 | 6.695777 | increase | increase | yes | yes |
| all | byte | G8 | roughness | 109.310069 | 109.263545 | increase | increase | yes | yes |
| all | byte | J16 | normal | 6.698851 | 6.698851 | increase | increase | yes | yes |
| all | byte | J16 | roughness | 109.310069 | 109.310069 | increase | increase | yes | yes |
| all | byte | J8 | normal | 6.698851 | 6.698851 | increase | increase | yes | yes |
| all | byte | J8 | roughness | 109.310069 | 109.310069 | increase | increase | yes | yes |
| all | continuous | G8 | normal | 0.673512 | 6.695777 | increase | increase | no | no |
| all | continuous | G8 | roughness | 10.368760 | 109.263545 | increase | increase | no | no |
| all | continuous | J16 | normal | 0.673512 | 0.677086 | increase | increase | yes | yes |
| all | continuous | J16 | roughness | 10.368760 | 10.456657 | increase | increase | yes | yes |
| all | continuous | J8 | normal | 0.673512 | 6.698851 | increase | increase | no | no |
| all | continuous | J8 | roughness | 10.368760 | 109.310069 | increase | increase | no | no |
| omit30 | byte | G8 | normal | 6.994474 | 6.991540 | increase | increase | yes | yes |
| omit30 | byte | G8 | roughness | 113.440279 | 113.395606 | increase | increase | yes | yes |
| omit30 | byte | J16 | normal | 6.994474 | 6.994474 | increase | increase | yes | yes |
| omit30 | byte | J16 | roughness | 113.440279 | 113.440279 | increase | increase | yes | yes |
| omit30 | byte | J8 | normal | 6.994474 | 6.994474 | increase | increase | yes | yes |
| omit30 | byte | J8 | roughness | 113.440279 | 113.440279 | increase | increase | yes | yes |
| omit30 | continuous | G8 | normal | -0.132458 | 6.991540 | decrease | increase | no | no |
| omit30 | continuous | G8 | roughness | -2.629264 | 113.395606 | decrease | increase | no | no |
| omit30 | continuous | J16 | normal | -0.132458 | -0.125054 | decrease | decrease | yes | yes |
| omit30 | continuous | J16 | roughness | -2.629264 | -2.481781 | decrease | decrease | yes | yes |
| omit30 | continuous | J8 | normal | -0.132458 | 6.994474 | decrease | increase | no | no |
| omit30 | continuous | J8 | roughness | -2.629264 | 113.440279 | decrease | increase | no | no |

This reconstruction met the joint G8 criterion.

Decision sets differed in 0 of 24 comparisons. The first path is primary.

## Record checks

| Source | Distinct bytes | Sharing a code | Plateau pairs | Distinct support pairs |
|---|---:|---:|---:|---:|
| Observed | 71 | 29 | 73 | 79 |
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

These records require a fixed decoder and shared inputs. They do not restore physical state or establish storage savings in a game. Run `python normal-geometry/state_replay_score.py`.
