# Where did the thickness contrast error enter?

**Repairing the earlier weather calculation saved more thickness contrast error.** The [decision](Plan.md) requires positive savings and a strict advantage with each fine reference at the hourly coarse setting. The 60-second control is separate.

The same 164 previously inspected synthetic storm pairs enter every comparison. Both histories start from the same initial state and swap two weather events. The prefix ends immediately before the common weather interval. The suffix is that interval. F means fine and C means coarse. FC repairs only the prefix of CC. CF repairs only the suffix.

## Mean absolute error in wet-first minus dry-first thickness

All values below are in mm, averaged over the early and late schedules. Savings subtract the repaired error from CC, so a negative value means the repair hurt. Step labels give fine and coarse settings. The reference always uses an unsplit fine suffix.

| Steps | FF | CF | FC | CC | Prefix savings | Suffix savings |
|---|---:|---:|---:|---:|---:|---:|
| 10 s / 1 h | 0 | 1.4798402e-2 | 3.2035195e-4 | 1.4750530e-2 | 1.4430178e-2 | -4.7872223e-5 |
| 2 s / 1 h | 0 | 1.4827151e-2 | 3.2190467e-4 | 1.4778472e-2 | 1.4456567e-2 | -4.8679005e-5 |
| Continuous / 1 h | 1.0715091e-17 | 1.4834336e-2 | 3.2229246e-4 | 1.4785456e-2 | 1.4463163e-2 | -4.8880382e-5 |
| 10 s / 60 s | 0 | 2.2456416e-4 | 1.2883067e-5 | 2.1440334e-4 | 2.0152028e-4 | -1.0160814e-5 |

The same comparison by schedule follows. Pair counts state how often each repair had lower contrast error. Ties use the fixed absolute tolerance of 10⁻⁹.

| Steps and timing | CC | FC | CF | Prefix better | Suffix better | Ties |
|---|---:|---:|---:|---:|---:|---:|
| 10 s / 1 h early | 1.4723879e-2 | 2.8948416e-4 | 1.4798402e-2 | 51 | 1 | 112 |
| 10 s / 1 h late | 1.4777181e-2 | 3.5121974e-4 | 1.4798402e-2 | 51 | 1 | 112 |
| 2 s / 1 h early | 1.4751821e-2 | 2.9113886e-4 | 1.4827151e-2 | 51 | 1 | 112 |
| 2 s / 1 h late | 1.4805123e-2 | 3.5267048e-4 | 1.4827151e-2 | 51 | 1 | 112 |
| Continuous / 1 h early | 1.4758805e-2 | 2.9155214e-4 | 1.4834336e-2 | 51 | 1 | 112 |
| Continuous / 1 h late | 1.4812107e-2 | 3.5303279e-4 | 1.4834336e-2 | 51 | 1 | 112 |
| 10 s / 60 s early | 2.1440334e-4 | 1.2883067e-5 | 2.2456416e-4 | 50 | 2 | 112 |
| 10 s / 60 s late | 2.1440334e-4 | 1.2883067e-5 | 2.2456416e-4 | 50 | 2 | 112 |

## What arrived at the boundary?

The first four numbers compare the coarse and fine states immediately before the skip. Thickness is in mm. The last three count pairs by the number of positive final reference gates.

| Steps | Thickness branch | Thickness contrast | Rime branch | Rime contrast | Zero | One | Two |
|---|---:|---:|---:|---:|---:|---:|---:|
| 10 s / 1 h | 1.8534747e-2 | 1.5655917e-2 | 3.0980257e-2 | 3.9796404e-2 | 63 | 17 | 84 |
| 2 s / 1 h | 1.8593077e-2 | 1.5686790e-2 | 3.1042342e-2 | 3.9884695e-2 | 63 | 17 | 84 |
| Continuous / 1 h | 1.8607667e-2 | 1.5694510e-2 | 3.1056188e-2 | 3.9900333e-2 | 63 | 17 | 84 |
| 10 s / 60 s | 3.6661072e-4 | 2.4650722e-4 | 5.2046374e-4 | 7.1176071e-4 | 63 | 17 | 84 |

## Propagation through a fixed material

The following diagnostics use the ten-second reference and hourly coarse updates. Errors average both schedules. Drift is the RMS change in the contrast when the update moves. Thickness uses mm. Packed frost is divided by 255. Normal errors are Euclidean distances between vectors. All 16 sites count, including closed ones.

| Output | CC error | FC error | CF error | CC drift | FC drift | CF drift |
|---|---:|---:|---:|---:|---:|---:|
| ice | 1.4750530e-2 | 3.2035195e-4 | 1.4798402e-2 | 4.3379973e-4 | 4.1013394e-4 | 0 |
| rime | 3.5046669e-2 | 1.7611022e-3 | 3.5651831e-2 | 9.6312908e-3 | 6.3508475e-3 | 0 |
| continuous | 1.4727194e-2 | 4.3674741e-4 | 1.5254506e-2 | 1.6836162e-5 | 2.2307296e-5 | 0 |
| packed | 1.4897178e-2 | 6.4562410e-4 | 1.5375418e-2 | 0 | 0 | 0 |
| rough | 5.9286830e-3 | 2.7952791e-4 | 6.1251745e-3 | 0 | 0 | 0 |
| normal | 7.9887498e-4 | 3.6395462e-5 | 8.2349130e-4 | 0 | 0 | 0 |

All paths and the target share a neural decoder and the target coverage of each history. This isolates the effect of the numerical state supplied to that decoder. The earlier analytic shading target is different.

## Cancellation in the thickness contrast

For the same primary setting, P is the signed error of CF and S the signed error of FC. I is the remaining signed error of CC after subtracting both. Entries are means in mm². The first six sum to the mean squared error of CC. Negative terms indicate cancellation. The decision uses absolute errors instead.

| Timing | P² | S² | I² | 2PS | 2PI | 2SI | CC squared error |
|---|---:|---:|---:|---:|---:|---:|---:|
| early | 1.7363779e-3 | 5.2130419e-6 | 1.0442787e-6 | -4.2190631e-5 | 7.1719682e-6 | 2.5406898e-6 | 1.7101572e-3 |
| late | 1.7363779e-3 | 6.0539505e-6 | 1.8354629e-6 | -4.5945635e-5 | 2.3670343e-5 | 1.8062875e-6 | 1.7237983e-3 |

[All rows](results.txt) include branch and contrast errors, counts, drift and signed terms for each setting. [Checks](verify_summary.py) compare the original FC thickness means with the [timing archive](../penalties/weather.txt). The prefix and suffix have unequal durations. This experiment measures neither the cost of a repair nor its visibility to players. It cannot establish behavior on new storms, real ice or player contact.
